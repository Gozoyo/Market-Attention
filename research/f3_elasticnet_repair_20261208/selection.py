"""Shared F3-style selection; arm differences only enter sector money budgets."""
import math
import numpy as np
import pandas as pd

SAME_COMPANY=[('GOOG','GOOGL'),('FOX','FOXA'),('NWS','NWSA'),('UA','UAA')]

def slots_for(shares,available,total=15):
    sectors=sorted(shares)
    if len(sectors)>total:raise ValueError('More eligible sectors than slots')
    quota={s:total*shares[s] for s in sectors}
    slots={s:min(available[s],max(1,int(quota[s]+1e-9))) for s in sectors}
    while sum(slots.values())>total:
        cs=[s for s in sectors if slots[s]>=2]
        if not cs:raise ValueError('Infeasible minimum slots')
        chosen=min(cs,key=lambda s:(quota[s]-slots[s],shares[s],s))
        slots[chosen]-=1
    while sum(slots.values())<total:
        cs=[s for s in sectors if slots[s]<available[s]]
        if not cs:break
        chosen=max(cs,key=lambda s:(quota[s]-slots[s],shares[s],s))
        slots[chosen]+=1
    return slots

def candidate_pools(rows):
    """rows already satisfy history, liquidity and historical SID membership."""
    by_sector={}
    for row in rows:by_sector.setdefault(row['sector'],[]).append(row)
    by_sector={s:sorted(rs,key=lambda r:(-r['dv'],r['sid'])) for s,rs in by_sector.items()}
    groups={t:i for i,g in enumerate(SAME_COMPANY) for t in g}
    ranked=sorted(rows,key=lambda r:(-r['dv'],r['sid']));seen=set();dedup=set()
    for r in ranked:
        key=('group',groups[r['ticker']]) if r['ticker'] in groups else ('sid',r['sid'])
        if key not in seen:dedup.add(r['sid']);seen.add(key)
    available={s:sum(r['sid'] in dedup for r in rs) for s,rs in by_sector.items()}
    by_sector={s:rs for s,rs in by_sector.items() if available[s]>0}
    totals={s:sum(r['dv'] for r in rs) for s,rs in by_sector.items()}
    shares={s:v/sum(totals.values()) for s,v in totals.items()}
    slots=slots_for(shares,available)
    pools={s:[r for r in rs if r['sid'] in dedup][:(10*slots[s]+2)//3] for s,rs in by_sector.items()}
    return shares,slots,pools

def select_common(shares,slots,pools,qualities,previous):
    selected={};audit=[]
    for sector in sorted(shares):
        raw=pools[sector]
        valid=[r for r in raw if qualities[r['sid']]['valid']]
        if not valid:
            selected[sector]=[]
            audit.extend(dict(sid=r['sid'],sector=sector,dv=r['dv'],valid=False,
                              reason=qualities[r['sid']]['reason'],score=None,selected=False,
                              slots=slots[sector],pool_size=len(raw)) for r in raw)
            continue
        f=pd.DataFrame([dict(sid=r['sid'],dv=r['dv'],**{k:qualities[r['sid']].get(k) for k in ('gpa','accr','roa')}) for r in valid]).set_index('sid')
        keys=['dv','roa'] if sector in ('XLF','XLRE') else ['dv','gpa','accr']
        if not np.isfinite(f[keys].to_numpy(float)).all():raise ValueError('Invalid quality passed filter')
        ranks=f[keys].rank(method='average',pct=True)
        score=.5*ranks.dv+.5*ranks.roa if sector in ('XLF','XLRE') else .5*ranks.dv+.25*ranks.gpa+.25*ranks.accr
        order=sorted(score.index,key=lambda sid:(-float(score[sid]),sid));rank={sid:i for i,sid in enumerate(order)}
        n=slots[sector]
        keep=sorted([sid for sid in previous if rank.get(sid,10**9)<2*n],key=rank.get)[:n]
        picks=keep+[sid for sid in order if sid not in keep][:n-len(keep)]
        selected[sector]=sorted(picks,key=rank.get)
        for r in raw:
            audit.append(dict(sid=r['sid'],sector=sector,dv=r['dv'],valid=qualities[r['sid']]['valid'],
                              reason=qualities[r['sid']]['reason'],score=float(score[r['sid']]) if r['sid'] in score else None,
                              selected=r['sid'] in picks,slots=n,pool_size=len(raw)))
    return selected,audit

def ranked_budget(scores):
    x=pd.Series(scores,dtype=float).sort_index()
    if len(x)<5 or not np.isfinite(x).all():raise ValueError('Insufficient complete sector scores')
    w=2*(x.rank(method='average')-1)/(len(x)*(len(x)-1))
    if abs(w.sum()-1)>1e-10:raise ValueError('Budget sum')
    return w.to_dict()

def bounded_dv(dv,budget,cap=.20):
    """Allocate up to budget, distribute over selected names; unused stays reserve."""
    keys=sorted(dv);out={k:0. for k in keys};remaining=min(float(budget),cap*len(keys))
    free=set(keys)
    while free and remaining>1e-14:
        total=sum(dv[k] for k in free)
        proposed={k:remaining*dv[k]/total for k in free}
        capped=[k for k in free if proposed[k]>cap+1e-12]
        if not capped:
            for k in free:out[k]=proposed[k]
            break
        for k in capped:out[k]=cap;remaining-=cap;free.remove(k)
    return out

def stock_book(sector_budget,slots,selected,dv):
    out={}
    for sector,picks in selected.items():
        budget=sector_budget.get(sector,0.)*len(picks)/slots[sector]
        out.update(bounded_dv({sid:dv[sid] for sid in picks},budget))
    return {sid:w for sid,w in out.items() if w>1e-14}
