"""Cloud-only analysis of five accepted native accounts; no strategy fitting."""
from pathlib import Path
import hashlib,json,math
import numpy as np
import pandas as pd
from base_analysis import account_frames,period_metrics,sharpe,drawdown_details

CASES=('B','EW','G','H','IV')
CONTRAST_NAMES=('G-B','G-EW','H-EW','H-B','H-IV')
CONTRAST=np.array([[-1,0,1,0,0],[0,-1,1,0,0],[0,-1,0,1,0],[-1,0,0,1,0],[0,0,0,1,-1]],float)
PERIODS=[('full_2010_2019_with_fallback','2010-01-01','2019-12-31'),
         ('initialization_2010_2014','2010-01-01','2014-12-31'),
         ('primary_2015_2019_continuous','2015-01-01','2019-12-31')]
PERIODS += [(str(y),f'{y}-01-01',f'{y}-12-31') for y in range(2010,2020)]

def paired_bootstrap(r,rf,length,replicates=2000):
    r=np.asarray(r);rf=np.asarray(rf);n=len(r)
    assert r.shape==(n,5) and rf.shape==(n,) and np.isfinite(r).all() and np.isfinite(rf).all()
    point=CONTRAST@sharpe(r,rf[:,None]);rng=np.random.default_rng(58510)
    boot=np.empty((replicates,5));blocks=math.ceil(n/length)
    for lo in range(0,replicates,128):
        size=min(128,replicates-lo)
        starts=rng.integers(0,n,(size,blocks))
        ix=((starts[...,None]+np.arange(length))%n).reshape(size,-1)[:,:n]
        boot[lo:lo+size]=sharpe(r[ix],rf[ix,None],axis=1)@CONTRAST.T
    sd=boot.std(axis=0,ddof=1);good=sd>1e-12;z=np.zeros_like(boot)
    z[:,good]=(boot[:,good]-point[good])/sd[good]
    assert np.isfinite(boot).all()
    cutoff=float(np.quantile(np.max(abs(z),axis=1),.95))
    return [dict(contrast=name,block_length=length,delta_sharpe=float(point[j]),
        simultaneous_lower=float(point[j]-cutoff*sd[j]),simultaneous_upper=float(point[j]+cutoff*sd[j]),
        bootstrap_sd=float(sd[j]),cutoff=cutoff,replicates=replicates,seed=58510) for j,name in enumerate(CONTRAST_NAMES)]

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(root):
    root=Path(root);out=root/'results';out.mkdir(exist_ok=True)
    data=json.loads((root/'input.json').read_text());manifest=json.loads((root/'manifest_frozen.json').read_text())
    assert sha(root/'input.json')==manifest['input_sha']
    for name,digest in manifest['files'].items():assert sha(root/name)==digest
    prices=pd.DataFrame(data['adjusted_close'],index=pd.to_datetime(data['dates']),columns=data['tickers'])
    rf=prices.BIL.pct_change(fill_method=None);rows=[];returns={};accounts={};provenance={};ddrows=[];concentration=[]
    for case in CASES:
        path=root/'data'/f'{case}.json';a=json.loads(path.read_text());accounts[case]=a
        receiptpath=root/'data'/f'receipt_{case}.json';receipt=json.loads(receiptpath.read_text())
        acceptance=json.loads((root/'audit/native'/case/'receipt.json').read_text())
        assert acceptance['status']=='PASS_native_internal_account_and_frozen_policy'
        assert acceptance['account_sha256']==sha(path) and acceptance['official_receipt_sha256']==sha(receiptpath)
        assert acceptance['input_sha256']==a['input_sha']==manifest['input_sha']
        assert acceptance['frozen_manifest_sha256']==sha(root/'manifest_frozen.json')
        assert receipt['status']=='Completed.' and receipt['backtest_id']==acceptance['backtest_id']
        daily,fills=account_frames(a);returns[case]=daily.return_net
        for label,start,end in PERIODS:rows.append(period_metrics(daily,fills,rf,case,label,start,end))
        for d in a['decisions']:
            if d['reason']=='monthly':
                w=np.array(list(d['sector_book'].values()))
                concentration.append(dict(case=case,date=d['date'],hhi=float(w@w),effective_sectors=float(1/(w@w)),
                    maximum_sector=float(w.max()),positive_sectors=int((w>1e-12).sum()),scale=d['scale']))
        provenance[case]=dict(backtest_id=receipt['backtest_id'],account_sha256=sha(path),receipt_sha256=sha(receiptpath),
            audit_sha256=sha(root/'audit/native'/case/'receipt.json'))
    results=pd.DataFrame(rows);paired=pd.DataFrame(returns)
    assert len(paired)==2516 and paired.notna().all().all()
    primary=paired.loc['2015':'2019'];intervals=[]
    for length in (21,63):intervals.extend(paired_bootstrap(primary,rf.reindex(primary.index),length))
    effects=[]
    for label,_,_ in PERIODS:
        z=results.loc[results.period==label].set_index('case').loc[list(CASES)]
        for j,name in enumerate(CONTRAST_NAMES):
            e=dict(period=label,contrast=name)
            for k in ['return_pct','cagr_252_pct','sharpe_bil','maxdd_pct','longest_calendar_days','half_turnover_annualized','avg_equity_pct','daily_vol_pct']:
                e['delta_'+k]=float(CONTRAST[j]@z[k].to_numpy())
            effects.append(e)
    results.to_csv(out/'results.csv',index=False)
    pd.DataFrame(effects).to_csv(out/'effects.csv',index=False)
    pd.DataFrame(intervals).to_csv(out/'primary_sharpe_intervals.csv',index=False)
    pd.DataFrame(concentration).to_csv(out/'monthly_concentration.csv',index=False)
    paired.to_csv(out/'paired_daily_returns_cloud_only.csv')
    # Native accounting curves remain inside QC; released summaries contain no provider quotes.
    control=[]
    parent=root/'parent_data'
    for case in ('B','EW'):
        old=json.loads((parent/f'{case}.json').read_text());new=accounts[case]
        oldnav=np.array([x['nav'] for x in old['daily']]);newnav=np.array([x['nav'] for x in new['daily']])
        control.append(dict(case=case,same_dates=[x['date'] for x in old['daily']]==[x['date'] for x in new['daily']],
            max_abs_nav_difference=float(abs(newnav-oldnav).max()),old_fills=len(old['fills']),new_fills=len(new['fills']),
            fills_exactly_equal=old['fills']==new['fills'],decisions_exactly_equal=old['decisions']==new['decisions']))
    (out/'control_reproduction.json').write_text(json.dumps(control,indent=2))
    report=dict(status='COMPLETE_ACCEPTED_NATIVE_GBDT_HRP_ANALYSIS',accounts=provenance,
        analysis_sha256=sha(root/'analysis.py'),base_analysis_sha256=sha(root/'base_analysis.py'),
        input_sha256=manifest['input_sha'],primary_sessions=len(primary),rows=len(results),
        outputs={p.name:sha(p) for p in out.iterdir() if p.is_file()})
    (out/'analysis_receipt.json').write_text(json.dumps(report,indent=2));return report
