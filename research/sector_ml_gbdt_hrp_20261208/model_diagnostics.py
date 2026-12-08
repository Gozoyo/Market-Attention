"""Derived prediction/weight diagnostics inside QC, without data exports."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from model import FEATURES

def run(root,panel,data):
    root=Path(root);out=root/'results';out.mkdir(exist_ok=True)
    rows=[];quarter=[]
    enmeta={m['model_asof']:m for m in data['metadata']}
    gm={m['model_asof']:m for m in data['gbdt_metadata']}
    dates=panel.index.get_level_values(0)
    # Monthly first-session decisions, with fully observed outcomes by 2019 end.
    firsts=pd.Series(dates.unique(),index=dates.unique()).groupby(dates.unique().to_period('M')).min()
    for date in firsts:
        day=str(date.date())
        if day<'2015-01-01' or day>'2019-12-31':continue
        row=data['signals'][day];truth=panel.xs(date)
        eligible=truth.loc[truth.eligible & truth.y_excess21.notna()]
        if eligible.empty:continue
        for name,field in [('G','gbdt'),('B','en')]:
            pred=pd.Series(row[field]).reindex(eligible.index);y=eligible.y_excess21
            asof=row['gbdt_asof'] if name=='G' else row['model_asof']
            baseline=gm[asof]['train_mean']
            assert np.isfinite(pred).all()
            ic=float(pred.rank().corr(y.rank())) if pred.nunique()>1 and y.nunique()>1 else None
            rows.append(dict(date=day,year=date.year,case=name,n=len(y),sse=float(((pred-y)**2).sum()),
                mean_sse=float(((baseline-y)**2).sum()),zero_sse=float((y*y).sum()),
                ic=ic,constant_score=pred.nunique()==1,model_asof=asof))
    monthly=pd.DataFrame(rows);summary=[]
    for label,lo,hi in [('primary',2015,2019)]+[(str(y),y,y) for y in range(2015,2020)]:
        for case in ('B','G'):
            z=monthly.loc[monthly.year.between(lo,hi)&(monthly.case==case)]
            summary.append(dict(period=label,case=case,months=len(z),observations=int(z.n.sum()),
                mse=z.sse.sum()/z.n.sum(),train_mean_mse=z.mean_sse.sum()/z.n.sum(),
                zero_mse=z.zero_sse.sum()/z.n.sum(),r2_vs_train_mean=1-z.sse.sum()/z.mean_sse.sum(),
                mean_defined_rank_ic=z.ic.mean(),defined_ic_months=int(z.ic.notna().sum()),
                constant_months=int(z.constant_score.sum())))
    pd.DataFrame(summary).to_csv(out/'prediction_summary.csv',index=False)
    monthly.to_csv(out/'prediction_monthly_aggregates.csv',index=False)
    for m in data['gbdt_metadata']:
        quarter.append(dict(asof=m['model_asof'],train_rows=m['train_rows'],train_months=len(m['train_dates']),
            train_label_end=m['train_label_end'],depth=m['selected_depth'],trees=m['selected_trees'],
            **m['feature_importance']))
    pd.DataFrame(quarter).to_csv(out/'gbdt_quarterly_summary.csv',index=False)
    risks=pd.DataFrame(data['risk_metadata']);risks['year']=pd.to_datetime(risks.date).dt.year
    # Only first signal of each month is committed; do not count unused daily candidates.
    risks=risks.loc[risks.date.isin([str(d.date()) for d in firsts])]
    risk_summary=[]
    for label,lo,hi in [('full',2010,2019),('primary',2015,2019)]+[(str(y),y,y) for y in range(2015,2020)]:
        for case in ('H','IV'):
            z=risks.loc[risks.year.between(lo,hi)&(risks.method==case)]
            risk_summary.append(dict(period=label,case=case,months=len(z),cap_bound_months=int(z.cap_bound.sum()),
                average_hhi=z.hhi.mean(),average_raw_max=z.raw_max.mean()))
    pd.DataFrame(risk_summary).to_csv(out/'risk_allocation_summary.csv',index=False)
    return dict(status='COMPLETE_DIAGNOSTICS',months=len(monthly)//2,quarters=len(quarter),
        note='IC averages exclude constant score months and report their count; no predictive independence or significance claim.')
