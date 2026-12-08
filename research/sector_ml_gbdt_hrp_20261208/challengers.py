"""Frozen causal shallow GBDT and capped HRP/IV; no network or trading I/O."""
import hashlib
import numpy as np
import pandas as pd
import scipy
import sklearn
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform
from sklearn.ensemble import GradientBoostingRegressor
from model import FEATURES, _validate_panel, _iso

GRID = ((1,50),(1,100),(2,50),(2,100))

def make_gbdt(depth, trees):
    return GradientBoostingRegressor(loss='squared_error',criterion='friedman_mse',
        learning_rate=.05,max_depth=depth,n_estimators=trees,min_samples_leaf=.10,
        subsample=1.,max_features=None,random_state=58510,n_iter_no_change=None)

def gbdt_predictions(panel):
    p=_validate_panel(panel)
    dates=p.index.get_level_values(0)
    calendar=dates.unique().sort_values()
    calendar=calendar[(calendar>='2015-01-01')&(calendar<='2019-12-31')]
    firsts=pd.Series(calendar,index=calendar).groupby(calendar.to_period('Q')).min()
    output=[];metadata=[]
    for period,asof in firsts.items():
        train=p.loc[(dates>='2010-01-01')&(dates<asof)&p.is_month_end&p.eligible
                    &p.y_excess21.notna()&(p.label_end<asof)]
        td=train.index.get_level_values(0)
        sse={g:0. for g in GRID};count=0;folds=[]
        for year in range(2013,asof.year):
            val=train.loc[td.year==year]
            if val.empty:continue
            boundary=val.index.get_level_values(0).min()
            fitrows=train.loc[(td<boundary)&(train.label_end<boundary)]
            if fitrows.empty:raise ValueError('Empty purged CV training')
            losses={}
            for g in GRID:
                model=make_gbdt(*g).fit(fitrows.loc[:,FEATURES],fitrows.y_excess21)
                error=model.predict(val.loc[:,FEATURES])-val.y_excess21.to_numpy()
                loss=float(error@error);sse[g]+=loss;losses[str(g)]=loss/len(val)
            count+=len(val)
            folds.append(dict(year=year,train_rows=len(fitrows),validation_rows=len(val),
                train_signal_end=_iso(fitrows.index.get_level_values(0).max()),
                train_label_end=_iso(fitrows.label_end.max()),validation_signal_start=_iso(boundary),
                validation_label_end=_iso(val.label_end.max()),mse=losses))
        if len(folds)<2:raise ValueError('Fewer than two annual forward folds')
        best=min(GRID,key=lambda g:(sse[g]/count,g[0],g[1]))
        model=make_gbdt(*best).fit(train.loc[:,FEATURES],train.y_excess21)
        use=p.loc[(dates.to_period('Q')==period)&(dates>=asof)&p.eligible]
        out=pd.DataFrame(index=use.index)
        out['score']=model.predict(use.loc[:,FEATURES])
        out['model_asof']=asof;out['train_label_end']=train.label_end.max()
        out['model_id']='GBDT_'+str(period)
        output.append(out)
        metadata.append(dict(model_id='GBDT_'+str(period),model_asof=_iso(asof),
            train_signal_start=_iso(td.min()),train_signal_end=_iso(td.max()),
            train_label_end=_iso(train.label_end.max()),train_rows=len(train),
            train_dates=[_iso(d) for d in td.unique()],selected_depth=best[0],selected_trees=best[1],
            cv_mse={str(g):sse[g]/count for g in GRID},folds=folds,
            train_mean=float(train.y_excess21.mean()),
            feature_importance=dict(zip(FEATURES,map(float,model.feature_importances_))),
            training_sha256=hashlib.sha256(train.loc[:,[*FEATURES,'y_excess21','label_end']].to_csv().encode()).hexdigest(),
            libraries=dict(numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__)))
    return pd.concat(output).sort_index(),metadata

def cap_weights(weights, cap=.25):
    w=pd.Series(weights,dtype=float).sort_index()
    if not np.isfinite(w).all() or (w<=0).any() or len(w)*cap<1-1e-12:
        raise ValueError('Invalid positive budget/cap')
    w=w/w.sum();free=list(w.index);out=pd.Series(0.,index=w.index);remaining=1.
    while free:
        proposal=w.loc[free]/w.loc[free].sum()*remaining
        hit=list(proposal.index[proposal>cap+1e-14])
        if not hit:
            out.loc[free]=proposal;break
        out.loc[hit]=cap;remaining-=cap*len(hit);free=[k for k in free if k not in hit]
    if abs(out.sum()-1)>1e-10 or out.max()>cap+1e-12:raise ValueError('Cap solver failed')
    return out

def risk_weights(returns,method='H',cap=.25):
    r=returns.sort_index(axis=1).astype(float)
    if len(r)!=126 or not np.isfinite(r.to_numpy()).all():raise ValueError('Need 126 complete returns')
    cov=r.cov().to_numpy();names=list(r.columns);v=np.diag(cov)
    if not (v>0).all():raise ValueError('Nonpositive variance')
    if method=='IV':raw=1/v;order=list(range(len(v)))
    elif method=='H':
        corr=cov/np.sqrt(v[:,None]*v[None,:]);corr=(corr+corr.T)/2
        dist=np.sqrt(np.clip((1-corr)/2,0,1));np.fill_diagonal(dist,0)
        tree=linkage(squareform(dist,checks=True),method='single',optimal_ordering=False)
        order=leaves_list(tree).tolist();raw=np.ones(len(v));groups=[order]
        def cluster_var(ix):
            sub=cov[np.ix_(ix,ix)];q=1/np.diag(sub);q/=q.sum()
            return float(q@sub@q)
        while groups:
            next_groups=[]
            for g in groups:
                if len(g)<=1:continue
                left,right=g[:len(g)//2],g[len(g)//2:]
                a,b=cluster_var(left),cluster_var(right)
                if a+b<=0:raise ValueError('Degenerate cluster covariance')
                alpha=b/(a+b);raw[left]*=alpha;raw[right]*=1-alpha
                next_groups.extend([left,right])
            groups=next_groups
    else:raise ValueError('Unknown risk method')
    raw=pd.Series(raw/raw.sum(),index=names)
    capped=cap_weights(raw,cap)
    return capped.to_dict(),dict(method=method,order=[names[i] for i in order],
        raw_max=float(raw.max()),cap_bound=bool(raw.max()>cap+1e-12),
        hhi=float(capped@capped),raw_weights=raw.to_dict(),
        covariance_sha256=hashlib.sha256(cov.tobytes()).hexdigest())

def causal_risk_budgets(close,signals):
    ret=close.pct_change(fill_method=None);out={};meta=[]
    for day,row in signals.items():
        stamp=pd.Timestamp(day);names=sorted(row['momentum'])
        hist=ret.loc[:stamp,names].tail(126)
        out[day]={}
        for method in ('H','IV'):
            weights,detail=risk_weights(hist,method)
            out[day][method]=weights
            meta.append(dict(date=day,start=_iso(hist.index[0]),end=_iso(hist.index[-1]),**detail))
    return out,meta
