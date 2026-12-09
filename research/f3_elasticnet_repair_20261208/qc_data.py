"""QC Research-only collector. No raw provider inputs leave QuantConnect."""
from AlgorithmImports import *
from datetime import datetime,timedelta
from pathlib import Path
from bisect import bisect_right
import json,hashlib,gc
import numpy as np
import pandas as pd
import original_f3 as legacy
from quality import quality_factors,eligible_snapshot,unique_membership,number,stamp
from selection import candidate_pools,select_common,ranked_budget,stock_book

PARENT_KEY='40672265/ml-abcd-v1/input.json'
PARENT_SHA='16553fc77e152f24d3b20a9a2b34ebbb1d9eda127a2cccd4753e381506d2f19d'
SECTORS=['XLB','XLC','XLE','XLF','XLI','XLK','XLP','XLRE','XLU','XLV','XLY']

def reports_at(fund,asof):
    result=[]
    for kind,window in [('income','12M'),('cashflow','12M'),('balance','3M'),('balance','12M')]:
        period=legacy.YEAR if window=='12M' else legacy.QUARTER
        ending,filed=legacy._report_dates(fund,kind,period)
        if ending is None or filed is None or not ending<=filed<=asof:continue
        r=dict(statement=kind,window=window,period=ending.isoformat(),filed=filed.isoformat(),asof=asof.isoformat())
        fields={'income':['gross_profit','net_income'],'cashflow':['operating_cash_flow'],'balance':['total_assets']}[kind]
        for field in fields:
            r[field]=number(legacy._period(legacy._get(fund,legacy.STATEMENTS[kind][0]+'.'+field),period))
        result.append(r)
    return result

def matrix(qb,symbols,start,end,normalization,field):
    history=qb.history(symbols,start,end,Resolution.DAILY,fill_forward=False,extended_market_hours=False,
                       data_normalization_mode=normalization)
    if history.empty:raise ValueError('Empty requested stock history')
    out=history[field].unstack(0).sort_index()
    out.columns=[str(c.id) for c in out.columns]
    out.index=pd.DatetimeIndex(out.index).tz_localize(None).normalize()
    if out.index.has_duplicates:raise ValueError('Duplicate daily dates')
    return out

def prepare(qb,root,state):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    raw=qb.object_store.read(PARENT_KEY)
    assert hashlib.sha256(raw.encode()).hexdigest()==PARENT_SHA
    parent=json.loads(raw);signals=parent['signals']
    dates=pd.DatetimeIndex(pd.to_datetime(parent['dates']))
    trading=dates[(dates>='2010-01-01')&(dates<='2019-12-31')]
    months=[d for i,d in enumerate(trading) if i==0 or d.month!=trading[i-1].month]
    assert len(months)==120
    snapshots={};sid_symbols={};source_audit=[]
    # Only retained monthly views are serialized. Every query stops in2019.
    for ticker in ['SPY']+SECTORS:
        state.update(stage='membership',current=ticker)
        checkpoint=root/('members_v2_'+ticker+'.json')
        if checkpoint.exists():
            cached=json.loads(checkpoint.read_text())
            snapshots[ticker]=cached['retained'];source_audit.extend(cached['audit'])
            sid_symbols.update({sid:Symbol(SecurityIdentifier.parse(sid),value) for sid,value in cached['symbols'].items()})
            continue
        etf=qb.add_equity(ticker).symbol
        univ=qb.add_universe(qb.universe.etf(etf))
        hist=qb.universe_history(univ,datetime(2009,6,1),datetime(2020,1,1))
        entries=sorted(hist.items(),key=lambda item:pd.Timestamp(item[0][-1]))
        times=[pd.Timestamp(k[-1]).to_pydatetime() for k,v in entries]
        if len(set(times))!=len(times):raise ValueError('Duplicate ETF source timestamp '+ticker)
        retained={};audit_start=len(source_audit);etf_symbols={}
        for day in months:
            signal=day.to_pydatetime()+timedelta(hours=16);cutoff=signal-timedelta(days=7)
            ix=bisect_right(times,cutoff)-1
            if ix<0:
                source_audit.append(dict(signal_date=str(day.date()),etf=ticker,status='unavailable',count=0));continue
            observed=times[ix]
            constituents=entries[ix][1]
            if not constituents:
                source_audit.append(dict(signal_date=str(day.date()),etf=ticker,status='empty',count=0));continue
            actual_times={pd.Timestamp(c.end_time).to_pydatetime() for c in constituents}
            if len(actual_times)!=1:raise ValueError('Mixed constituent source dates '+ticker+' '+str(day.date()))
            time=next(iter(actual_times))
            if time>observed or time>cutoff:raise ValueError('Future constituent source timestamp')
            if (signal-time).days>62:
                source_audit.append(dict(signal_date=str(day.date()),etf=ticker,status='stale',time=time.isoformat(),age_days=(signal-time).days,count=0));continue
            members=[];missing_weights=0
            for c in constituents:
                s=c.symbol
                if s.security_type!=SecurityType.EQUITY or (c.weight is not None and float(c.weight)<=0):continue
                missing_weights+=int(c.weight is None)
                sid=str(s.id);members.append(sid);sid_symbols[sid]=s
                etf_symbols[sid]=str(s.value)
            if len(members)!=len(set(members)):raise ValueError('Duplicate ETF constituent SID')
            if members:
                retained[str(day.date())]=dict(time=time.isoformat(),members=members)
                source_audit.append(dict(signal_date=str(day.date()),etf=ticker,status='retained',time=time.isoformat(),observation_time=observed.isoformat(),age_days=(signal-time).days,count=len(members),missing_weights=missing_weights))
            else:source_audit.append(dict(signal_date=str(day.date()),etf=ticker,status='empty',time=time.isoformat(),age_days=(signal-time).days,count=0))
        snapshots[ticker]=retained
        checkpoint.write_text(json.dumps(dict(retained=retained,audit=source_audit[audit_start:],symbols=etf_symbols),separators=(',',':')))
        del hist,entries;gc.collect()
    (root/'membership_cloud_only.json').write_text(json.dumps(snapshots,separators=(',',':')))
    month_rows={};allids=set();classification=[]
    for day in months:
        key=str(day.date());row=signals[key]
        eligible=set(row['momentum'])
        if key not in snapshots['SPY']:raise ValueError('No lagged SPY membership '+key)
        spy=snapshots['SPY'][key]['members']
        sector_members={s:snapshots[s][key]['members'] for s in eligible if key in snapshots[s]}
        # Reassignment conflicts considered across ALL available sector lists,
        # including a newly launched fund still short of252price observations.
        all_members={s:snapshots[s][key]['members'] for s in SECTORS if key in snapshots[s]}
        membership,counts=unique_membership(spy,all_members)
        counts['excluded_unqualified_sector']=sum(s not in sector_members for s in membership.values())
        membership={sid:s for sid,s in membership.items() if s in sector_members}
        if len(set(membership.values()))<5:raise ValueError('Insufficient mapped sectors '+key)
        month_rows[key]=membership;allids.update(membership)
        classification.append(dict(signal_date=key,spy_members=len(spy),eligible_sectors=len(eligible),mapped=len(membership),**counts))
    state.update(stage='prices',unique_sids=len(allids))
    stocks=[sid_symbols[sid] for sid in sorted(allids)]
    # Request RAW together once; DV uses raw price and raw volume, no adjusted-volume inference.
    h=qb.history(stocks,datetime(2009,1,1),datetime(2020,1,1),Resolution.DAILY,fill_forward=False,
                 extended_market_hours=False,data_normalization_mode=DataNormalizationMode.RAW)
    rawclose=h['close'].unstack(0).sort_index();volume=h['volume'].unstack(0).sort_index()
    for frame in (rawclose,volume):
        frame.columns=[str(c.id) for c in frame.columns]
        frame.index=pd.DatetimeIndex(frame.index).tz_localize(None).normalize()
    dv=(rawclose*volume).reindex(dates).rolling(63,min_periods=63).mean()
    count=rawclose.reindex(dates).notna().rolling(253,min_periods=1).sum()
    del h,rawclose,volume;gc.collect()
    common={};coverage=[];lineages={};cache={};prior=[]
    for i,day in enumerate(months):
        key=str(day.date());signal=day+pd.Timedelta(hours=16)
        state.update(stage='quality',month=key,completed_months=i)
        rows=[]
        for sid,sector in month_rows[key].items():
            if sid not in dv.columns or count.at[day,sid]<252:continue
            val=number(dv.at[day,sid])
            if val is None or val<=0:continue
            rows.append(dict(sid=sid,ticker=str(sid_symbols[sid].value),sector=sector,dv=val))
        shares,slots,pools=candidate_pools(rows)
        if len(shares)<5:raise ValueError('Insufficient price-qualified sectors '+key)
        candidates={r['sid']:r for pool in pools.values() for r in pool};q={}
        signal_month=signal.to_period('M')
        snapshot_dates=[(signal if p==signal_month else p.end_time.normalize()+pd.Timedelta(hours=16)) for p in pd.period_range(signal_month-48,signal_month,freq='M')]
        for query in snapshot_dates:
            for sid in sorted(candidates):
                ck=(sid,query.isoformat())
                if ck not in cache:cache[ck]=reports_at(Fundamental.for_date(query.to_pydatetime(),sid_symbols[sid]),query)
        for sid,r in candidates.items():
            reports=[rr for query in snapshot_dates for rr in cache[sid,query.isoformat()]]
            q[sid]=quality_factors(reports,signal,asset_business=r['sector'] in ('XLF','XLRE'))
            coverage.append(dict(signal_date=key,sid=sid,sector=r['sector'],valid=q[sid]['valid'],reason=q[sid]['reason']))
            lineages[key+'|'+sid]=q[sid]
        picks,selection_audit=select_common(shares,slots,pools,q,prior)
        prior=[sid for group in picks.values() for sid in group]
        stockdv={r['sid']:r['dv'] for r in rows}
        en=signals[key].get('en')
        if day.year>=2015:
            if not en or not set(shares).issubset(en):raise ValueError('Frozen EN coverage mismatch '+key)
            if signals[key]['model_asof']>key or signals[key]['train_label_end']>=signals[key]['model_asof']:raise ValueError('Future model cutoff')
        ew={s:1/len(shares) for s in shares}
        budgets=dict(DV=shares,EW=ew,EN=ew if day.year<2015 else ranked_budget({s:en[s] for s in shares}))
        common[key]=dict(slots=slots,selected=picks,selection_audit=selection_audit,budgets=budgets,
                         books={case:stock_book(budget,slots,picks,stockdv) for case,budget in budgets.items()},
                         model_asof=signals[key].get('model_asof'),train_label_end=signals[key].get('train_label_end'))
    chosen=sorted({sid for row in common.values() for case in row['books'].values() for sid in case})
    state.update(stage='risk_price_history',selected_sids=len(chosen))
    adj=matrix(qb,[sid_symbols[s] for s in chosen],datetime(2009,1,1),datetime(2020,1,1),DataNormalizationMode.ADJUSTED,'close').reindex(dates)
    cols=list(adj.columns)
    packed=dict(version='f3-en-repair-v1',parent_input_sha=PARENT_SHA,dates=[str(d.date()) for d in dates],sids=cols,
                symbols={sid:str(sid_symbols[sid].value) for sid in cols},
                adjusted_close=adj.where(pd.notna(adj),None).astype(object).where(pd.notna(adj),None).values.tolist(),
                monthly=common,bil_prices=[row[parent['tickers'].index('BIL')] for row in parent['adjusted_close']],
                source_audit=source_audit,classification_audit=classification,quality_coverage=coverage,quality_lineage=lineages)
    encoded=json.dumps(packed,separators=(',',':'),allow_nan=False)
    (root/'input_cloud_only.json').write_bytes(encoded.encode())
    summary=dict(status='COLLECTED_NOT_BACKTESTED',months=len(common),selected_sids=len(chosen),input_sha=hashlib.sha256(encoded.encode()).hexdigest(),
                 membership_rows=len(source_audit),quality_rows=len(coverage),quality_valid=sum(r['valid'] for r in coverage),
                 same_early_books=all(r['books']['EN']==r['books']['EW'] for d,r in common.items() if d<'2015-01-01'))
    (root/'data_summary.json').write_text(json.dumps(summary,indent=2));state.update(stage='complete',summary=summary)
    return packed,encoded
