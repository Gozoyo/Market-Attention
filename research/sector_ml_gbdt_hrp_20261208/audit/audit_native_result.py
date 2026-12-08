"""Read-only ABCD native audit. No provider requests, strategy simulation or fitting.

Usage: python audit_native_result.py --account A.json --receipt receipt_A.json --case A
All account observations must come from the native run. Policy replay only checks
recorded decisions and never constructs a substitute PnL path.
"""
from pathlib import Path
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime
import argparse,hashlib,json,math
import numpy as np
import pandas as pd

OUT=Path(__file__).resolve().parent
BASE=OUT.parent
SECTORS={'XLB','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY','XLRE','XLC'}
CASES=('B','EW','G','H','IV')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def close(a,b,*,atol=1e-8,rtol=1e-12,label='value'):
    assert math.isfinite(float(a)) and math.isfinite(float(b)),(label,a,b)
    assert abs(a-b)<=atol+rtol*max(abs(a),abs(b)),(label,a,b,a-b)
def mapclose(a,b,label,atol=1e-10):
    assert set(a)==set(b),(label,'keys',set(a)^set(b))
    for k in a:close(a[k],b[k],atol=atol,label=label+':'+k)
def rank(scores):
    x=pd.Series(scores,dtype=float)
    assert len(x)>=9 and x.notna().all() and set(x.index)<=SECTORS
    z=2*(x.rank(method='average')-1)/(len(x)*(len(x)-1))
    close(z.sum(),1,label='budget sum');assert z.max()<=.25+1e-12
    return z.to_dict()

def strict_sources(account,receipt,case,start,end,purpose,account_path):
    frozen=load(BASE/'manifest_frozen.json');project=load(BASE/'project.json')
    assert case in CASES and account['case']==receipt['case']==case
    assert receipt['status']=='Completed.' and receipt['backtest_id'] and receipt['compile_id']
    assert receipt['name']=='MLGH_v1_'+case+'_2010_2019'
    assert purpose=='development_full', 'Only explicit complete development accounts accepted by this entry point'
    assert start=='2010-01-01' and end=='2019-12-31'
    expected=dict(case=case,start=start,end=end,input_key=project['input_key'],input_sha=project['input_sha256'],
                  output_key=f"{project['project_id']}/ml-gh-v1/{case}.json")
    assert receipt['parameters']==expected,('parameters',receipt['parameters'],expected)
    assert account['input_sha']==frozen['input_sha']==project['input_sha256']==sha(BASE/'input.json')
    if 'account_sha256' in receipt:
        assert receipt['account_sha256']==sha(account_path),'Native account bytes do not match official receipt'
    else:
        # Official completion can precede ObjectStore replication. Require the
        # later actual export receipt, never replace it by a locally invented pin.
        export_path=Path(account_path).parent/('export_receipt_'+case+'.json')
        export=load(export_path)
        assert export['case']==case and export['output_key']==expected['output_key']
        assert export['raw_sha256']==sha(account_path),'ObjectStore raw export SHA mismatch'
        assert len(export['compressed_sha256'])==64
        summary=receipt['native_summary']
        assert summary['case']==case and summary['key']==expected['output_key']
        assert summary['days']==len(account['daily']) and summary['fills']==len(account['fills'])
        assert summary['rejects']==len(account['rejected_orders'])==0
        close(summary['fees'],account['total_fees'],label='official logged fees')
        close(summary['funding'],account['total_funding'],label='official logged funding')
        completed=[line.split('ML_RESULT ',1)[1] for line in receipt['logs'] if 'ML_RESULT ' in line]
        assert len(completed)==1 and json.loads(completed[0])==summary
        assert any(receipt['backtest_id'] in line and 'Launching analysis' in line for line in receipt['logs'])
    for name,pin in frozen['files'].items():assert sha(BASE/name)==pin,('frozen source changed',name)
    assert {'main.py','policy.py'}<=set(receipt['source_sha256'])<=set(frozen['files']), 'Required or unexpected compiled module'
    for name,pin in receipt['source_sha256'].items():assert pin==frozen['files'][name],('compiled source',name)
    assert account['transaction_fee_bps']==10 and account['funding_rate']==.05
    assert not account['rejected_orders'],account['rejected_orders']
    close(account['initial_cash'],10_000_000,label='initial cash')
    return frozen

def replay_signals(data,case,calendar):
    dates=data['dates'];cols={t:k for k,t in enumerate(data['tickers'])}
    prices=np.asarray(data['adjusted_close'],float);ret=np.full_like(prices,np.nan)
    ret[1:]=prices[1:]/prices[:-1]-1
    book={};signal_month=None;execution_month=None;used=0.;last_update=-10000;old_delta=None;scale=1.
    output=[];all_days=[];fallback=0
    for trade_date in calendar:
        idx=bisect_left(dates,trade_date)-1
        if idx<0:continue
        day=dates[idx]
        if day<'2010-01-01' or day not in data['signals']:continue
        row=data['signals'][day]
        assert row['momentum'] and set(row['momentum'])<=SECTORS
        if case in ('H','IV'):
            candidate=row['risk'][case]
            assert set(candidate)==set(row['momentum'])
            close(sum(candidate.values()),1,label='risk budget sum')
            assert min(candidate.values())>0 and max(candidate.values())<=.25+1e-12
        elif case=='G' and row.get('gbdt'):
            assert row['gbdt_asof']<=day and row['gbdt_label_end']<row['gbdt_asof']
            assert set(row['gbdt'])==set(row['momentum'])
            candidate=rank(row['gbdt'])
        elif case=='EW':candidate=rank({k:0. for k in row['momentum']})
        elif case=='B' and row.get('en'):
            assert row['model_asof']<=day and row['train_label_end']<row['model_asof']
            assert set(row['en'])==set(row['momentum'])
            candidate=rank(row['en'])
        else:
            candidate=rank(row['momentum'])
            fallback+=case in ('B','G')
        if trade_date[:7]!=execution_month:execution_month=trade_date[:7];used=0.
        delta={t:candidate.get(t,0)-book.get(t,0) for t in sorted(set(candidate)|set(book))}
        distance=.5*sum(abs(v) for v in delta.values())
        reason=None;migrated=0.
        if day[:7]!=signal_month:
            signal_month=day[:7];book=dict(candidate);last_update=idx;old_delta=None;reason='monthly'
        else:
            armed=distance>=.1-1e-12
            aligned=old_delta is not None and sum(v*old_delta.get(t,0) for t,v in delta.items())>0
            if False and armed and aligned and idx-last_update>=5 and used<.2-1e-12:
                migrated=min(distance,.1,.2-used)
                book={t:book.get(t,0)+migrated/distance*v for t,v in delta.items()}
                book={t:v for t,v in book.items() if v>1e-12}
                used+=migrated;last_update=idx;old_delta=None;reason='event'
            else:old_delta=dict(delta) if armed else None
        names=sorted(book);hist=ret[idx-20:idx+1,[cols[t] for t in names]]
        assert hist.shape==(21,len(names)) and np.isfinite(hist).all()
        sigma=float(np.std(hist@np.array([book[t] for t in names]),ddof=1)*np.sqrt(252))
        wanted=min(1.,.15/max(sigma,1e-10))
        if reason is not None or abs(wanted-scale)>.1:
            reason=reason or 'volatility';scale=wanted
            targets={t:.99*scale*v for t,v in book.items()};targets['BIL']=.99*(1-scale)
            output.append(dict(date=trade_date,signal_date=day,reason=reason,model_asof=row.get('gbdt_asof') if case=='G' else row.get('model_asof'),scale=scale,
                estimated_sigma=sigma,sector_book=dict(book),candidate=candidate,event_migration=migrated,
                month_event_used=used,distance=distance,targets=targets))
        all_days.append(dict(date=trade_date,signal_date=day,scale=scale,estimated_sigma=sigma,
            wanted_scale=wanted,reason=reason or 'none',month_event_used=used,book_distance=distance,
            eligible_count=len(candidate),held_budget_count=sum(v>1e-12 for v in book.values())))
    return output,all_days,fallback

def audit_decisions(account,data,calendar):
    expected,days,fallback=replay_signals(data,account['case'],calendar)
    assert len(expected)==len(account['decisions']),('decision count',len(expected),len(account['decisions']))
    close(account['fallback_days'],fallback,label='fallback days')
    seen=set();plans={};submission_rows=[]
    prior_h={}
    observations={r['date']:r for r in account['daily']}
    splits=defaultdict(set)
    for action in account['corporate_actions']:
        if action['kind']=='split' and 'warning' not in action.get('type','').lower():splits[action['date']].add(action['ticker'])
    prior_by_date={}
    for day in calendar:prior_by_date[day]=prior_h;prior_h=observations[day]['holdings']
    for e,a in zip(expected,account['decisions']):
        for k in ['date','signal_date','reason','model_asof']:assert e[k]==a[k],(k,e[k],a[k])
        assert a['date'] not in seen;seen.add(a['date'])
        clock=datetime.fromisoformat(a['time']);assert str(clock.date())==a['date']
        assert clock.strftime('%H:%M:%S') in ('15:44:00','12:44:00'),('submission time',a['time'])
        for k in ['scale','estimated_sigma','event_migration','month_event_used','distance']:close(e[k],a[k],label=k)
        for k in ['sector_book','candidate','targets']:mapclose(e[k],a[k],k)
        close(sum(a['targets'].values()),.99,label='99 percent total target')
        assert a['nav_at_submission']>0
        assert [o['quantity'] for o in a['orders']]==sorted(o['quantity'] for o in a['orders']), 'Sales-first order priority'
        for o in a['orders']:
            assert o['ticker'] in SECTORS|{'BIL'} and o['order_id'] not in plans
            target=a['targets'].get(o['ticker'],0)
            assert o['minute_price_used']>0
            desired=math.floor(a['nav_at_submission']*target/o['minute_price_used']) if target>0 else 0
            assert desired==o['target_quantity'] and o['quantity']==desired-o['current_quantity']
            assert o['quantity']!=0 and o['quantity']==int(o['quantity'])
            if o['ticker'] not in splits[a['date']]:
                assert o['current_quantity']==int(prior_by_date[a['date']].get(o['ticker'],{}).get('quantity',0)),('submission prior quantity',a['date'],o)
            plans[o['order_id']]={**o,'date':a['date'],'submission_time':a['time'],'reason':a['reason']}
            submission_rows.append({**plans[o['order_id']],'signal_date':a['signal_date'],
                'nav_at_submission':a['nav_at_submission'],'target_weight':target})
    return days,plans,submission_rows

def audit_fills(account,plans):
    fills_by_date=defaultdict(list);totals=defaultdict(float);identities=set();rows=[]
    for f in account['fills']:
        uid=(f['order_id'],f['event_id']);assert uid not in identities;identities.add(uid)
        assert f['order_id'] in plans,('unplanned native fill',f)
        p=plans[f['order_id']]
        assert f['ticker']==p['ticker'] and f['date']==p['date']
        assert f['quantity']*p['quantity']>0
        close(f['notional'],abs(f['quantity']*f['price']),label='fill notional')
        close(f['fee'],.001*f['notional'],atol=1e-6,label='10 bps actual fill fee')
        submitted=datetime.fromisoformat(p['submission_time']);filled=datetime.fromisoformat(f['time'])
        assert (filled-submitted).total_seconds()==16*60,('MOC close timing',submitted,filled)
        assert f['tag'].startswith(account['case']+'|'+p['reason']+'|')
        totals[f['order_id']]+=f['quantity'];fills_by_date[f['date']].append(f)
        rows.append({**f,'submission_price':p['minute_price_used'],
            'price_change_since_submission':f['price']/p['minute_price_used']-1})
    assert set(totals)==set(plans),('unfilled submitted orders',set(plans)-set(totals))
    for oid,quantity in totals.items():close(quantity,plans[oid]['quantity'],label='complete fill quantity')
    close(sum(f['fee'] for f in account['fills']),account['total_fees'],atol=1e-5,label='total fees')
    return fills_by_date,rows

def audit_cash(account,fills_by_date,calendar):
    acts=defaultdict(list)
    for a in account['corporate_actions']:acts[a['date']].append(a)
    previous_cash=account['initial_cash'];previous_nav=account['initial_cash'];previous_h={}
    previous_date=None;fee_total=0.;funding_total=0.;rows=[];quantity_checks=[]
    for d in account['daily']:
        day=d['date'];h=d['holdings'];now=datetime.fromisoformat(d['time'])
        assert now.strftime('%H:%M:%S') in ('16:01:00','13:01:00') and str(now.date())==day
        assert 'SPY' not in h and set(h)<=SECTORS|{'BIL'}
        for ticker,pos in h.items():
            assert pos['quantity']>=0 and pos['price']>0
            close(pos['value'],pos['quantity']*pos['price'],atol=1e-5,label='position value '+ticker)
        close(d['nav'],d['cash']+sum(p['value'] for p in h.values()),atol=1e-5,label='NAV identity')
        close(d['accounting_error'],0,atol=1e-5,label='accounting error')
        close(d['equity'],sum(v['value'] for t,v in h.items() if t in SECTORS),atol=1e-5,label='equity')
        close(d['bil'],h.get('BIL',{}).get('value',0),atol=1e-5,label='BIL')
        ff=fills_by_date.get(day,[])
        assert all(datetime.fromisoformat(f['time'])<now for f in ff)
        fees=sum(f['fee'] for f in ff);net_buy=sum(f['quantity']*f['price'] for f in ff)
        days=0 if previous_date is None else (pd.Timestamp(day)-pd.Timestamp(previous_date)).days
        funding=max(0.,-previous_cash)*.05*days/365
        fee_total+=fees;funding_total+=funding
        close(d['fees'],fee_total,atol=1e-5,label='daily fees cumulative')
        close(d['funding'],funding_total,atol=1e-5,label='lagged-cash funding cumulative')
        dividends=sum(a['quantity']*a['distribution'] for a in acts.get(day,[]) if a['kind']=='dividend')
        residual=d['cash']-previous_cash-dividends+net_buy+fees+funding
        split_tickers={a['ticker'] for a in acts.get(day,[]) if a['kind']=='split' and 'warning' not in a.get('type','').lower()}
        for ticker in set(previous_h)|set(h)|{f['ticker'] for f in ff}:
            prior_qty=previous_h.get(ticker,{}).get('quantity',0.)
            traded_qty=sum(f['quantity'] for f in ff if f['ticker']==ticker)
            actual=h.get(ticker,{}).get('quantity',0.)
            qres=actual-prior_qty-traded_qty
            quantity_checks.append(dict(date=day,ticker=ticker,previous_quantity=prior_qty,filled_quantity=traded_qty,
                closing_quantity=actual,unadjusted_quantity_residual=qres,split_observed=ticker in split_tickers))
            if ticker not in split_tickers:close(qres,0,atol=1e-7,label='quantity bridge '+ticker+' '+day)
        traded=sum(f['notional'] for f in ff)
        equity_traded=sum(f['notional'] for f in ff if f['ticker'] in SECTORS)
        rows.append(dict(date=day,prior_nav=previous_nav,nav=d['nav'],return_net=d['nav']/previous_nav-1,
            prior_cash=previous_cash,cash=d['cash'],dividend_cash_recorded=dividends,net_purchase=net_buy,
            fees=fees,funding=funding,funding_calendar_days=days,cash_bridge_unexplained=residual,
            split_count=len(split_tickers),equity_exposure=d['equity']/d['nav'],bil_exposure=d['bil']/d['nav'],
            cash_exposure=d['cash']/d['nav'],half_turnover=traded/(2*previous_nav),
            half_equity_turnover=equity_traded/(2*previous_nav),traded_notional=traded,
            fills=len(ff),scale=d['scale']))
        previous_cash=d['cash'];previous_nav=d['nav'];previous_h=h;previous_date=day
    close(funding_total,account['total_funding'],atol=1e-5,label='total funding')
    return pd.DataFrame(rows),pd.DataFrame(quantity_checks)

def drawdown(nav,prior_nav,prior_date):
    peak=float(prior_nav);peak_date=pd.Timestamp(prior_date);deepest=0.;episodes=[];active=False
    for date,value in nav.items():
        date=pd.Timestamp(date)
        if value>=peak-1e-10:
            if active:episodes.append(dict(peak_date=str(peak_date.date()),end_date=str(date.date()),
                calendar_days=(date-peak_date).days,censored=False));active=False
            peak=float(value);peak_date=date
        else:
            active=True;deepest=max(deepest,1-value/peak)
    if active:episodes.append(dict(peak_date=str(peak_date.date()),end_date=str(nav.index[-1].date()),
        calendar_days=(nav.index[-1]-peak_date).days,censored=True))
    longest=max(episodes,key=lambda r:r['calendar_days']) if episodes else dict(peak_date=None,end_date=None,calendar_days=0,censored=False)
    return deepest,longest

def metrics(bridge,data,account):
    b=bridge.copy();b.index=pd.to_datetime(b.date);b=b.drop(columns='date')
    prices=pd.DataFrame(data['adjusted_close'],columns=data['tickers'],index=pd.to_datetime(data['dates']))
    rf=prices.BIL.pct_change(fill_method=None);rows=[]
    periods=[('2010_2019','2010-01-01','2019-12-31'),('initialization_2010_2014','2010-01-01','2014-12-31'),
             ('forward_development_2015_2019','2015-01-01','2019-12-31')]
    periods += [(str(y),f'{y}-01-01',f'{y}-12-31') for y in range(2010,2020)]
    deploy=bridge.loc[bridge.fills>0,'date'].iloc[0]
    for label,start,end in periods:
        z=b.loc[start:end];r=z.return_net;excess=r-rf.reindex(z.index)
        assert excess.notna().all()
        prior=z.iloc[0].prior_nav;k=b.index.get_loc(z.index[0]);prior_date=b.index[k-1] if k else pd.Timestamp(start)
        dd,longest=drawdown(z.nav,prior,prior_date)
        total=z.iloc[-1]['nav']/prior-1
        rows.append(dict(case=account['case'],period=label,first_session=str(z.index[0].date()),last_session=str(z.index[-1].date()),
            days=len(z),return_net=total,cagr_252=(1+total)**(252/len(z))-1,
            sharpe_bil_proxy=float(excess.mean()/excess.std(ddof=1)*np.sqrt(252)),
            max_drawdown=dd,daily_volatility=float(r.std(ddof=1)),longest_calendar_days=longest['calendar_days'],
            longest_peak_date=longest['peak_date'],longest_end_date=longest['end_date'],longest_censored=longest['censored'],
            fees=z.fees.sum(),funding=z.funding.sum(),average_equity_exposure=z.equity_exposure.mean(),
            half_turnover_annualized=z.half_turnover.sum()*252/len(z),
            half_equity_turnover_annualized=z.half_equity_turnover.sum()*252/len(z),
            half_turnover_ex_initial_annualized=z.loc[z.index!=pd.Timestamp(deploy),'half_turnover'].sum()*252/len(z),
            trade_days=int((z.fills>0).sum()),negative_cash_days=int((z.cash<0).sum()),minimum_cash_ratio=z.cash_exposure.min()))
    return pd.DataFrame(rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('--account',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True)
    p.add_argument('--case',choices=CASES,required=True);p.add_argument('--purpose',default='development_full')
    p.add_argument('--start',default='2010-01-01');p.add_argument('--end',default='2019-12-31');args=p.parse_args()
    account=load(args.account);receipt=load(args.receipt);data=load(BASE/'input.json')
    strict_sources(account,receipt,args.case,args.start,args.end,args.purpose,args.account)
    expected_dates=[d for d in data['dates'] if args.start<=d<=args.end]
    assert len(expected_dates)==2516
    assert [r['date'] for r in account['daily']]==expected_dates,'Incomplete/duplicate/unexpected native dates'
    days,plans,submissions=audit_decisions(account,data,expected_dates)
    fills,fillrows=audit_fills(account,plans)
    bridge,quantities=audit_cash(account,fills,expected_dates)
    directory=OUT/'native'/args.case;directory.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(days).to_csv(directory/'policy_replay.csv',index=False)
    pd.DataFrame(submissions).to_csv(directory/'submission_checks.csv',index=False)
    pd.DataFrame(fillrows).to_csv(directory/'fills_checked.csv',index=False)
    bridge.to_csv(directory/'daily_account_bridge.csv',index=False)
    quantities.to_csv(directory/'quantity_bridge.csv',index=False)
    pending=bridge.loc[bridge.cash_bridge_unexplained.abs()>1e-4]
    pending.to_csv(directory/'unexplained_cash.csv',index=False)
    # Never silently use cash residual as a dividend adjustment.
    measured=metrics(bridge,data,account);measured.to_csv(directory/'metrics.csv',index=False)
    terminal_diff=account['terminal_nav']-account['daily'][-1]['nav']
    split_gaps=quantities[quantities.split_observed & (quantities.unadjusted_quantity_residual.abs()>1e-7)]
    status='PASS_native_internal_account_and_frozen_policy' if pending.empty and split_gaps.empty and abs(terminal_diff)<=1e-4 else 'HOLD_unresolved_accounting'
    report=dict(status=status,case=args.case,analysis_run_purpose=args.purpose,backtest_id=receipt['backtest_id'],
        source_quality='official_completed_receipt_plus_native_account',
        account_sha256=sha(args.account),official_receipt_sha256=sha(args.receipt),frozen_manifest_sha256=sha(BASE/'manifest_frozen.json'),
        export_receipt_sha256=sha(args.account.parent/('export_receipt_'+args.case+'.json')) if 'account_sha256' not in receipt else None,
        input_sha256=sha(BASE/'input.json'),script_sha256=sha(Path(__file__)),daily_observations=len(expected_dates),
        decisions=len(account['decisions']),fills=len(account['fills']),rejected_orders=0,
        unexplained_cash_days=len(pending),maximum_unexplained_cash=float(bridge.cash_bridge_unexplained.abs().max()),
        split_quantity_gaps=len(split_gaps),terminal_minus_last_observed_nav=terminal_diff,
        total_fees=account['total_fees'],total_funding=account['total_funding'],
        limits=['Native event ledger and official Completed parameters are checked; official API order-event pagination is not independently compared by this script.',
            'Minute sizing price is logged and integer-floor checked; quote timestamp/age is not exported.',
            'Signal returns and BIL excess use the frozen adjusted-price ratio proxy, not a claimed exact reinvestment accounting identity.',
            'Daily financing carries the previous observed cash across calendar days; intraday and intermediate action cash changes are not measured.',
            'Metrics remain descriptive development results, including the previously observed historical period.'])
    (directory/'receipt.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2));assert status.startswith('PASS'),status

if __name__=='__main__':main()
