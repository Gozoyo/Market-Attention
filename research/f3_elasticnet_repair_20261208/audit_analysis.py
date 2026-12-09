"""Cloud-only acceptance and aggregate analysis of repaired DV/EW/EN accounts.

No fitting, provider calls, or raw-data exports. Call run with exact native input
bytes and official receipts. All results are withheld if an audit fails.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from pathlib import Path
from bisect import bisect_left
import hashlib,json,math
import numpy as np
import pandas as pd
from metrics_base import account_frames,period_metrics,sharpe

CASES=('DV','EW','EN')
CONTRAST_NAMES=('EN-EW','EN-DV')
CONTRAST=np.array([[0,-1,1],[-1,0,1]],float)
PERIODS=[('full_2010_2019','2010-01-01','2019-12-31'),
         ('initialization_2010_2014','2010-01-01','2014-12-31'),
         ('primary_2015_2019_continuous','2015-01-01','2019-12-31')]
PERIODS += [(str(y),f'{y}-01-01',f'{y}-12-31') for y in range(2010,2020)]

def require(test,message):
    if not bool(test):raise ValueError(message)

def digest(text):return hashlib.sha256(text.encode('utf8')).hexdigest()

def verify_execution_payload(data,input_text):
    """Bind stripped native bytes to full collected input and every used field."""
    payload=json.loads(input_text)
    full_sha=digest(json.dumps(data,separators=(',',':'),allow_nan=False))
    require(payload['full_input_sha']==full_sha,'Execution/full input SHA mismatch')
    for key in ('version','parent_input_sha','dates','sids','symbols','adjusted_close'):
        require(payload[key]==data[key],'Execution payload/full data mismatch '+key)
    monthly={day:{key:row[key] for key in ('books','budgets','model_asof','train_label_end')}
             for day,row in data['monthly'].items()}
    require(payload['monthly']==monthly,'Execution payload/full data mismatch monthly')
    return digest(input_text),full_sha

def close(a,b,message,atol=1e-6,rtol=1e-10):
    require(np.allclose(a,b,atol=atol,rtol=rtol,equal_nan=False),message)

def same_weights(a,b,message):
    require(set(a)==set(b),message+' keys')
    close([a[k] for k in sorted(a)],[b[k] for k in sorted(b)],message,atol=1e-12,rtol=1e-11)

def paired_bootstrap(returns,bil_returns,block_length,replicates=2000,seed=58510):
    """Paired circular blocks; simultaneous2contrast max-standardized deviations.

    Recompute account Sharpe, then contrast. This is not Sharpe of a spread and
    does not refit the model. The family excludes prior project research searches.
    """
    r=np.asarray(returns,float);rf=np.asarray(bil_returns,float)
    require(r.ndim==2 and r.shape[1]==3 and rf.shape==(len(r),),'Bootstrap shape')
    require(np.isfinite(r).all() and np.isfinite(rf).all() and len(r)>=block_length,'Bootstrap finite/length')
    point=CONTRAST@sharpe(r,rf[:,None],axis=0)
    require(np.isfinite(point).all(),'Undefined observed Sharpe')
    rng=np.random.default_rng(seed);n=len(r);blocks=math.ceil(n/block_length)
    boot=np.empty((replicates,2))
    for lo in range(0,replicates,128):
        size=min(128,replicates-lo)
        starts=rng.integers(0,n,(size,blocks))
        ix=((starts[...,None]+np.arange(block_length))%n).reshape(size,-1)[:,:n]
        boot[lo:lo+size]=sharpe(r[ix],rf[ix,None],axis=1)@CONTRAST.T
    require(np.isfinite(boot).all(),'Undefined replicate Sharpe')
    sd=boot.std(axis=0,ddof=1);degenerate=sd<=1e-12
    require(not np.any(degenerate & ((abs(point)>1e-12)|(abs(boot).max(axis=0)>1e-12))),
            'Nonzero degenerate contrast needs separate inference')
    z=np.zeros_like(boot)
    z[:,~degenerate]=(boot[:,~degenerate]-point[~degenerate])/sd[~degenerate]
    cutoff=float(np.quantile(abs(z).max(axis=1),.95))
    halfwidth=cutoff*sd;halfwidth[degenerate]=0;point[degenerate]=0
    return [dict(contrast=name,block_length=block_length,delta_sharpe=float(point[j]),
                 simultaneous_lower=float(point[j]-halfwidth[j]),simultaneous_upper=float(point[j]+halfwidth[j]),
                 bootstrap_sd=float(sd[j]),cutoff=cutoff,degenerate_zero_contrast=bool(degenerate[j]),
                 replicates=replicates,seed=seed,family_size=2) for j,name in enumerate(CONTRAST_NAMES)]

def _holdings(row):
    out={}
    for key,h in row['holdings'].items():
        sid=h['sid'];require(sid not in out,'Duplicate holding SID')
        require(key in ('BIL','SPY') or key==sid,'Holding key/SID disagreement')
        require(np.isfinite([h['quantity'],h['price'],h['value']]).all(),'Nonfinite holding')
        require(h['quantity']>=-1e-9 and h['price']>=0,'Short or negative price')
        close(h['value'],h['quantity']*h['price'],'Holding value identity')
        out[sid]=h
    return out

def audit_cash(account,daily,fills):
    """Reconcile quantities, fills, dividends, split fractions, financing and cash.

    US equity events occur before the regular trading-session orders. Exact
    simultaneous dividend/split cases are checked by the cash bridge and kept in
    the aggregate count; event logs remain cloud-only for further inspection.
    """
    actions=defaultdict(list)
    for a in account['corporate_actions']:actions[a['date']].append(a)
    by_fills={str(d.date()):z for d,z in fills.groupby('date')}
    previous={};cash=float(account['initial_cash']);last_date=None;cum_funding=0.
    max_cash=max_qty=max_nav=max_fee=0.;fractional_splits=0;simultaneous=0
    event_counts=Counter()
    for row in account['daily']:
        day=row['date'];date=pd.Timestamp(day);holdings=_holdings(row)
        require('SPY' not in row['holdings'],'Benchmark traded')
        q={sid:float(h['quantity']) for sid,h in previous.items()}
        split_cash=0.;dividend_cash=0.;today=actions[day]
        split_sids=set();div_sids=set()
        for a in today:
            event_counts[a['kind']]+=1
            if a['kind']=='split' and str(a['type']).replace('_','').lower()=='splitoccurred':
                sid=a['sid'];factor=float(a['factor']);require(factor>0,'Invalid split factor')
                before=q.get(sid,0.);ideal=before/factor;after=math.trunc(ideal)
                # The engine truncates fractional split shares and pays their value.
                remainder=ideal-after;q[sid]=float(after);split_sids.add(sid)
                if abs(remainder)>1e-8:
                    require('post_split_security_price' in a,'Missing split cash-in-lieu price')
                    split_cash+=remainder*float(a['post_split_security_price']);fractional_splits+=1
                if 'post_split_quantity' in a:
                    close(a['post_split_quantity'],after,'Split quantity mismatch '+day,atol=1e-6,rtol=0)
            elif a['kind']=='dividend':
                require(np.isfinite([a['quantity'],a['distribution']]).all(),'Invalid dividend')
                dividend_cash+=float(a['quantity'])*float(a['distribution']);div_sids.add(a['sid'])
        simultaneous+=len(split_sids & div_sids)
        signed=fees=0.
        if day in by_fills:
            for _,f in by_fills[day].iterrows():
                sid=f.sid;require(sid in q or f.quantity>0,'Sale of absent SID '+day)
                q[sid]=q.get(sid,0.)+float(f.quantity)
                require(q[sid]>=-1e-7,'Fill created short position '+day)
                signed+=float(f.quantity)*float(f.price);fees+=float(f.fee)
                err=abs(float(f.fee)-float(f.notional)*.001);max_fee=max(max_fee,err)
                close(f.fee,f.notional*.001,'Actual fill not charged10bp '+day,atol=1e-5,rtol=1e-9)
        span=0 if last_date is None else (date-last_date).days
        funding=max(0.,-cash)*.05*span/365;cum_funding+=funding
        close(row['funding'],cum_funding,'Financing recurrence '+day,atol=.0001,rtol=1e-9)
        expected=cash-signed-fees+dividend_cash+split_cash-funding
        error=abs(float(row['cash'])-expected);max_cash=max(max_cash,error)
        close(row['cash'],expected,'Unexplained cash flow '+day,atol=.02,rtol=1e-10)
        for sid in set(q)|set(holdings):
            error=abs(q.get(sid,0.)-float(holdings.get(sid,{}).get('quantity',0.)))
            max_qty=max(max_qty,error);require(error<1e-6,'Quantity bridge '+day+' '+sid)
        total=sum(float(h['value']) for h in holdings.values())
        error=abs(float(row['nav'])-float(row['cash'])-total);max_nav=max(max_nav,error)
        require(error<.02,'Cash/holdings NAV bridge '+day)
        close(row['accounting_error'],float(row['nav'])-float(row['cash'])-total,'Logged accounting residual')
        close(row['bil'],sum(h['value'] for h in holdings.values() if h['ticker']=='BIL'),'BIL holdings value')
        close(row['equity'],total-row['bil'],'Equity holdings value')
        previous=holdings;cash=float(row['cash']);last_date=date
    return dict(max_cash_bridge_error_usd=max_cash,max_quantity_bridge_error=max_qty,
                max_nav_identity_error_usd=max_nav,max_fee_10bp_error_usd=max_fee,
                fractional_split_events=fractional_splits,simultaneous_split_dividend_sids=simultaneous,
                corporate_action_counts=dict(event_counts))

def audit_policy(data,account):
    dates=data['dates'];columns={sid:i for i,sid in enumerate(data['sids'])}
    price=np.asarray(data['adjusted_close'],float);ret=np.full_like(price,np.nan);ret[1:]=price[1:]/price[:-1]-1
    case=account['case'];decisions={d['date']:d for d in account['decisions']}
    require(len(decisions)==len(account['decisions']),'Duplicate decision date')
    require(set(decisions).issubset({d['date'] for d in account['daily']}),'Decision outside account')
    retire=defaultdict(set)
    for a in account['corporate_actions']:
        if a['kind']=='delisting':retire[a['date']].add(a['sid'])
    retired=set();book={};book_date=None;scale=1.;monthly_count=0;reason_counts=Counter()
    asset_sid={key:h['sid'] for row in account['daily'] for key,h in row['holdings'].items()}
    for daily in account['daily']:
        day=daily['date'];retired.update(retire[day]);book={k:v for k,v in book.items() if k not in retired}
        idx=bisect_left(dates,day)-1;signal=dates[idx]
        monthly=signal in data['monthly'] and signal>='2010-01-01'
        if monthly:
            book={k:v for k,v in data['monthly'][signal]['books'][case].items() if k not in retired};book_date=signal
        if book_date is None:
            require(day not in decisions,'Decision before initial stock selection');continue
        names=sorted(book);hist=ret[idx-20:idx+1,[columns[k] for k in names]]
        require(hist.shape[0]==21 and np.isfinite(hist).all(),'Missing causal risk history')
        sigma=float(np.std(hist@np.array([book[k] for k in names]),ddof=1)*np.sqrt(252)) if names else 0.
        wanted=min(1.,.15/max(sigma,1e-10));required=monthly or abs(wanted-scale)>.10
        d=decisions.get(day)
        require(not required or d is not None,'Missing required portfolio adjustment '+day)
        if d is not None:
            require(d['signal_date']==signal and signal<day,'Noncausal signal/execution date')
            require(d['book_signal_date']==book_date,'Wrong monthly book date')
            require(d['reason'] in ('monthly','volatility','corporate_exit'),'Unknown trade reason')
            require(not monthly or d['reason']=='monthly','Monthly trade reason mismatch')
            require(monthly or not required or d['reason'] in ('volatility','corporate_exit'),'Risk trade reason mismatch')
            require(required or d['reason']=='corporate_exit','Untriggered trade')
            row=data['monthly'][book_date]
            same_weights(d['stock_book'],book,'Native book/frozen book')
            same_weights(d['sector_budget'],row['budgets'][case],'Native sector budget')
            close(d['estimated_sigma'],sigma,'Native risk estimate',atol=1e-11)
            close(d['scale'],wanted,'Native risk scale',atol=1e-11)
            targets={k:.99*wanted*v for k,v in book.items()};targets['BIL']=.99-sum(targets.values())
            same_weights(d['targets'],targets,'Native asset targets')
            require(sum(targets.values())<=.99+1e-12 and min(targets.values())>=-1e-12,'Target leverage/short')
            if case=='EN' and book_date>='2015-01-01':
                require(row['model_asof']<=book_date and row['train_label_end']<row['model_asof'],'Future model')
                require(d['model_asof']==row['model_asof'],'Model provenance differs')
            nav=float(d['nav_at_submission']);require(nav>0,'Nonpositive submission NAV')
            pending={r['sid']:float(r['remaining_quantity']) for r in d.get('pending_orders',[])}
            require(len(pending)==len(d.get('pending_orders',[])),'Duplicate pending-order SID')
            quantities=[]
            for order in d['orders']:
                key=order['ticker'];weight=targets.get(key,0.);p=float(order['minute_price_used'])
                expected=math.floor(nav*weight/p) if weight>0 else 0
                require(expected==order['target_quantity'],'Target integer sizing')
                sid=asset_sid.get(key,key);pending_qty=pending.get(sid,0.)
                require(order['current_quantity']+pending_qty>=0,'Open orders imply short exposure')
                require(order['quantity']==expected-order['current_quantity']-pending_qty,'Order delta sizing')
                quantities.append(order['quantity'])
            require(quantities==sorted(quantities),'Orders not sells-first')
            scale=wanted;monthly_count+=int(monthly);reason_counts[d['reason']]+=1
        close(daily['scale'],scale,'Daily scale differs from policy',atol=1e-11)
    require(monthly_count==120,'Not120monthly execution decisions')
    return dict(monthly_decisions=monthly_count,reason_counts=dict(reason_counts),decision_count=len(decisions))

def run(data,accounts,receipts,*,input_text,source_sha256,account_texts=None,receipt_texts=None,output_dir=None):
    """Return JSON-compatible aggregate results only, after all acceptance gates."""
    require(set(accounts)==set(CASES) and set(receipts)==set(CASES),'Require DV EW EN accounts/receipts')
    input_sha,full_sha=verify_execution_payload(data,input_text)
    dates=pd.DatetimeIndex(pd.to_datetime(data['dates']));expected=dates[(dates>='2010-01-01')&(dates<='2019-12-31')]
    require(len(expected)==2516 and expected.is_unique and expected.is_monotonic_increasing,'Frozen session calendar')
    rf=pd.Series(data['bil_prices'],index=dates,dtype=float).pct_change(fill_method=None)
    frames={};audit={};rows=[];provenance={};concentration=[]
    for case in CASES:
        a=accounts[case];receipt=receipts[case]
        require(a['case']==case and a['input_sha']==input_sha,'Account identity/input pin '+case)
        require(receipt['status']=='Completed.' and bool(receipt['backtest_id']),'Official completion '+case)
        p=receipt['parameters']
        require(p['case']==case and p['input_sha']==input_sha and p['start']=='2010-01-01' and p['end']=='2019-12-31','Official parameters '+case)
        require(receipt['source_sha256']==source_sha256,'Official source manifest '+case)
        require(float(a['initial_cash'])==10000000 and a['transaction_fee_bps']==10 and a['funding_rate']==.05,'Account costs/start '+case)
        require(not a['rejected_orders'],'Rejected/cancelled orders require diagnosis '+case)
        daily,fills=account_frames(a);frames[case]=(daily,fills)
        require(daily.index.equals(expected),'Native date calendar mismatch '+case)
        require(not fills[['order_id','event_id']].duplicated().any(),'Duplicate fill events')
        close(fills.fee.sum(),a['total_fees'],'Total fill fees');close(daily.funding.iloc[-1],a['total_funding'],'Total funding')
        close(daily.nav.iloc[-1],a['terminal_nav'],'Terminal/lastclose bridge',atol=.02)
        native=receipt['native_summary']
        require(native['case']==case and native['days']==2516 and native['fills']==len(fills) and native['rejects']==0,'Official/native summary '+case)
        close(native['fees'],a['total_fees'],'Official fee summary')
        audit[case]=dict(status='PASS',**audit_cash(a,daily,fills),**audit_policy(data,a))
        for label,start,end in PERIODS:rows.append(period_metrics(daily,fills,rf,case,label,start,end))
        for year in range(2010,2020):
            ds=[d for d in a['decisions'] if d['reason']=='monthly' and d['date'].startswith(str(year))]
            stats=[]
            for d in ds:
                w=np.asarray(list(d['sector_budget'].values()),float);stock=np.asarray(list(d['stock_book'].values()),float)
                stats.append(dict(sector_hhi=float(w@w),effective_sectors=float(1/(w@w)),
                                  maximum_sector=float(w.max()),positive_sectors=int((w>1e-12).sum()),
                                  selected_positive_stock_names=len(stock),stock_budget=float(stock.sum()),scale=float(d['scale'])))
            concentration.append(dict(case=case,year=year,monthly_decisions=len(ds),
                                      **{k:float(np.mean([r[k] for r in stats])) for k in stats[0]}))
        provenance[case]=dict(backtest_id=receipt['backtest_id'],compile_id=receipt.get('compile_id'),
                              input_sha256=input_sha,source_sha256=source_sha256,
                              account_sha256=digest(account_texts[case]) if account_texts else digest(json.dumps(a,sort_keys=True,separators=(',',':'))),
                              account_hash_basis='exact_native_archive_utf8' if account_texts else 'canonical_parsed_object_utf8',
                              receipt_sha256=digest(receipt_texts[case]) if receipt_texts else digest(json.dumps(receipt,sort_keys=True,separators=(',',':'))))
    early={case:frames[case][0].loc[:'2014-12-31'] for case in ('EW','EN')}
    require(early['EW'][['nav','cash','equity','bil','fees','funding','scale']].equals(early['EN'][['nav','cash','equity','bil','fees','funding','scale']]),'EN/EW pre2015 account path differs')
    for field in ('daily','fills'):
        x=[r for r in accounts['EW'][field] if r['date']<'2015-01-01']
        y=[r for r in accounts['EN'][field] if r['date']<'2015-01-01']
        if field=='fills':
            x=[{k:v for k,v in r.items() if k!='tag'} for r in x];y=[{k:v for k,v in r.items() if k!='tag'} for r in y]
        require(x==y,'EN/EW pre2015 '+field+' differ')
    paired=pd.DataFrame({case:frames[case][0].return_net for case in CASES})
    require(paired.notna().all().all(),'Nonpaired account returns');primary=paired.loc['2015':'2019'];intervals=[]
    for length in (21,63):intervals.extend(paired_bootstrap(primary.to_numpy(),rf.reindex(primary.index).to_numpy(),length))
    results=pd.DataFrame(rows);effects=[]
    for label,_,_ in PERIODS:
        z=results.loc[results.period==label].set_index('case').loc[list(CASES)]
        for j,name in enumerate(CONTRAST_NAMES):
            e=dict(period=label,contrast=name)
            for key in ('return_pct','cagr_252_pct','sharpe_bil','maxdd_pct','longest_calendar_days','half_turnover_annualized','avg_equity_pct','daily_vol_pct'):
                e['delta_'+key]=float(CONTRAST[j]@z[key].to_numpy())
            effects.append(e)
    coverage=[]
    if data.get('quality_coverage'):
        groups=defaultdict(list)
        for r in data['quality_coverage']:groups[(int(r['signal_date'][:4]),r['sector'])].append(r)
        for (year,sector),rs in sorted(groups.items()):
            coverage.append(dict(year=year,sector=sector,candidate_stock_months=len(rs),valid=sum(r['valid'] for r in rs),
                                 valid_pct=100*sum(r['valid'] for r in rs)/len(rs),reason_counts=dict(Counter(r['reason'] for r in rs))))
    source=[]
    if data.get('source_audit'):
        groups=defaultdict(list)
        for r in data['source_audit']:groups[(int(r['signal_date'][:4]),r['etf'])].append(r)
        for (year,etf),rs in sorted(groups.items()):
            kept=[r for r in rs if r.get('status','retained')=='retained']
            source.append(dict(year=year,etf=etf,months=len(rs),status_counts=dict(Counter(r.get('status','retained') for r in rs)),
                               maximum_source_age=max((r['age_days'] for r in kept),default=None),
                               minimum_members=min((r['count'] for r in kept),default=None),maximum_members=max((r['count'] for r in kept),default=None),
                               missing_weight_member_months=sum(r.get('missing_weights',0) for r in kept)))
    en_months=[r for d,r in data['monthly'].items() if d>='2015-01-01']
    equal_budget=sum(all(abs(v-1/len(r['budgets']['EN']))<1e-12 for v in r['budgets']['EN'].values()) for r in en_months)
    out=dict(status='PASS_NATIVE_F3_REPAIR_EN_ANALYSIS',audit=audit,provenance=provenance,
             native_input_sha256=input_sha,full_input_sha256=full_sha,results=rows,effects=effects,
             primary_sharpe_intervals=intervals,annual_concentration=concentration,quality_coverage=coverage,source_coverage=source,
             en_equal_budget_months=equal_budget,en_months=len(en_months),pre2015_EN_EW_identical=True,
             primary_sessions=len(primary),limitations=['2010–2019 was previously viewed development data, not a pristine holdout.',
                'Two-contrast intervals do not correct historical project searches or refit model estimation.',
                'ETF membership is a historical sector proxy; provider vintage/publication integrity is not independently proven.',
                'Daily close funding uses the prior observed cash balance; intraday financing is not measured.'])
    # Provider quotes, lineages, holdings, fills and daily account series are deliberately omitted.
    out=json.loads(json.dumps(out,allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic) else str(x)))
    if output_dir is not None:
        dest=Path(output_dir);dest.mkdir(parents=True,exist_ok=True)
        (dest/'aggregate_analysis.json').write_text(json.dumps(out,indent=2))
        for name in ('results','effects','primary_sharpe_intervals','annual_concentration','quality_coverage','source_coverage'):
            pd.DataFrame(out[name]).to_csv(dest/(name+'.csv'),index=False)
    return out
