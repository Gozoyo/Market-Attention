"""Pure annual-statement quality contract; no QC data or performance access."""
from __future__ import annotations
from datetime import datetime, timedelta
import math

def stamp(x):
    if x is None:return None
    if isinstance(x,datetime):return x.replace(tzinfo=None)
    try:return datetime.fromisoformat(str(x).replace('Z','')).replace(tzinfo=None)
    except (ValueError,TypeError):return None

def number(x):
    try:
        x=float(x)
        return x if math.isfinite(x) else None
    except (ValueError,TypeError,OverflowError):return None

def valid_report(report,signal):
    dates=[stamp(report.get(k)) for k in ('period','filed','asof')]
    return all(dates) and dates[0]<=dates[1]<=dates[2]<=stamp(signal)

def quality_factors(reports,signal,asset_business=False):
    """Select latest annual income period; never silently move to an older year."""
    signal=stamp(signal)
    valid=[dict(r) for r in reports if valid_report(r,signal)]
    incomes=[r for r in valid if r['statement']=='income' and r['window']=='12M']
    if not incomes:return dict(valid=False,reason='no_dated_annual_income')
    current=max(incomes,key=lambda r:(stamp(r['period']),stamp(r['asof']),stamp(r['filed'])))
    period=stamp(current['period'])
    if (signal-period).days>550:return dict(valid=False,reason='stale_annual_income')
    ni=number(current.get('net_income'));gp=number(current.get('gross_profit'))
    balances={}
    for r in sorted(valid,key=lambda r:(stamp(r['asof']),stamp(r['filed']),r['window'])):
        if r['statement']=='balance' and r['window'] in ('3M','12M'):
            balances[stamp(r['period'])]=r
    if period not in balances:return dict(valid=False,reason='missing_aligned_current_assets',period=str(period.date()))
    try:prior_date=period.replace(year=period.year-1)
    except ValueError:prior_date=period.replace(year=period.year-1,day=28)
    previous=[d for d in balances if d<period and abs((d-prior_date).days)<=35]
    if len(previous)!=1:return dict(valid=False,reason='missing_or_ambiguous_prior_assets',period=str(period.date()),prior_candidates=len(previous))
    prior=previous[0];a=number(balances[period].get('total_assets'));a0=number(balances[prior].get('total_assets'))
    if a is None or a0 is None or a<=0 or a0<=0:return dict(valid=False,reason='invalid_aligned_asset_endpoint')
    if ni is None:return dict(valid=False,reason='missing_annual_net_income')
    avg=(a+a0)/2
    used=[current,balances[period],balances[prior]]
    result=dict(valid=True,reason='valid',period=str(period.date()),prior_asset_period=str(prior.date()),
                roa=ni/avg,gpa=None,accr=None,metric='roa' if asset_business else 'gpa_accr',
                current_assets=a,prior_assets=a0,net_income=ni)
    if not asset_business:
        cash=[r for r in valid if r['statement']=='cashflow' and r['window']=='12M' and stamp(r['period'])==period]
        if not cash:return dict(valid=False,reason='missing_aligned_annual_cashflow',period=str(period.date()))
        cf=max(cash,key=lambda r:(stamp(r['asof']),stamp(r['filed'])))
        ocf=number(cf.get('operating_cash_flow'))
        if gp is None or ocf is None:return dict(valid=False,reason='missing_gross_profit_or_cashflow')
        result.update(gpa=gp/a,accr=-(ni-ocf)/avg,operating_cash_flow=ocf,gross_profit=gp)
        used.append(cf)
    result['lineage']=[{k:r.get(k) for k in ('statement','window','period','filed','asof')} for r in used]
    return result

def eligible_snapshot(snapshots,signal,max_age=62,lag=7):
    """Choose complete historical snapshot, never future-fill; metadata retained."""
    signal=stamp(signal);cutoff=signal-timedelta(days=lag)
    eligible=[s for s in snapshots if stamp(s['time'])<=cutoff]
    if not eligible:return None,'missing'
    current=max(eligible,key=lambda s:stamp(s['time']))
    if (signal-stamp(current['time'])).days>max_age:return None,'stale'
    return current,'valid'

def unique_membership(spy,sector_snapshots):
    """Intersection by SID, excluding overlapping sector memberships."""
    memberships={}
    for sector,ids in sector_snapshots.items():
        for sid in set(ids)&set(spy):memberships.setdefault(sid,[]).append(sector)
    accepted={sid:sectors[0] for sid,sectors in memberships.items() if len(sectors)==1}
    return accepted,dict(overlap=sum(len(s)>1 for s in memberships.values()),unmapped=len(set(spy)-set(memberships)))
