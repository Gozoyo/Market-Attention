"""Independent input checks, run inside QC; no PnL reconstruction."""
import json,hashlib
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage,to_tree
from scipy.spatial.distance import squareform

def independent_risk(r,method):
    cov=r.cov();names=list(cov.columns)
    if method=='IV':w=1/np.diag(cov)
    else:
        corr=r.corr().to_numpy();d=np.sqrt(np.clip((1-corr)/2,0,1));d=(d+d.T)/2;np.fill_diagonal(d,0.)
        z=linkage(squareform(d),method='single');order=to_tree(z).pre_order()
        def variance(indexes):
            c=cov.iloc[indexes,indexes].to_numpy();x=1/np.diag(c);x/=sum(x);return np.sum(c*np.outer(x,x))
        def partition(ix,mass):
            if len(ix)==1:return {ix[0]:mass}
            mid=len(ix)//2;a,b=ix[:mid],ix[mid:];va,vb=variance(a),variance(b)
            return {**partition(a,mass*vb/(va+vb)),**partition(b,mass*va/(va+vb))}
        v=partition(order,1.);w=np.array([v[i] for i in range(len(names))])
    # Independent scalar bisection projection: capped proportional weights.
    w=w/sum(w);low,high=0.,1/min(w)
    for _ in range(100):
        middle=(low+high)/2
        if sum(np.minimum(.25,middle*w))>1:high=middle
        else:low=middle
    return dict(zip(names,np.minimum(.25,(low+high)/2*w)))

def verify(data,parent):
    assert data['parent_input_sha256']==hashlib.sha256(parent.encode()).hexdigest()
    p=json.loads(parent)
    for key in ['dates','tickers','adjusted_close','metadata']:assert data[key]==p[key],key
    prices=pd.DataFrame(data['adjusted_close'],index=pd.to_datetime(data['dates']),columns=data['tickers'])
    returns=prices.pct_change(fill_method=None);risk_error=0.;n=0
    for day,row in data['signals'].items():
        assert {k:row[k] for k in p['signals'][day]}==p['signals'][day]
        names=sorted(row['momentum']);hist=returns.loc[:day,names].tail(126)
        assert hist.index.max()<=pd.Timestamp(day) and len(hist)==126
        for method in ('H','IV'):
            expected=independent_risk(hist,method)
            diff=max(abs(expected[k]-row['risk'][method][k]) for k in names)
            risk_error=max(risk_error,diff);assert diff<1e-10,(day,method,diff);n+=1
        if row.get('gbdt'):
            assert row['gbdt_label_end']<row['gbdt_asof']<=day
            assert set(row['gbdt'])==set(names) and np.isfinite(list(row['gbdt'].values())).all()
        else:assert day<'2015-01-01'
    for m in data['gbdt_metadata']:
        assert m['train_signal_start']>='2010-01-01'
        assert m['train_label_end']<m['model_asof']<='2019-12-31'
        assert m['selected_depth'] in (1,2) and m['selected_trees'] in (50,100)
        for f in m['folds']:
            assert f['train_label_end']<f['validation_signal_start']
            assert f['validation_label_end']<m['model_asof']
    return dict(status='PASS_INDEPENDENT_RISK_AND_INPUT_LINEAGE',risk_budgets_checked=n,
        maximum_weight_difference=risk_error,gbdt_quarters=len(data['gbdt_metadata']),
        scope='Independent correlation/recursive/capping replay; inherited B/EW inputs exact; supervised date metadata checked. Synthetic future-label invariance separately tested; tree forecasts are not independently reimplemented.')
