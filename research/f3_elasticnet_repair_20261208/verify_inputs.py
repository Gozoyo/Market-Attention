"""Data acceptance gate; contains no account-return inspection or fitting."""
from pathlib import Path
from datetime import datetime,timedelta
import json,hashlib
import numpy as np
import pandas as pd
from quality import valid_report

def verify(data,root):
    root=Path(root);out=root/'audit';out.mkdir(exist_ok=True)
    dates=pd.DatetimeIndex(data['dates']);assert dates.is_unique and dates.is_monotonic_increasing
    trading=dates[(dates>='2010-01-01')&(dates<='2019-12-31')]
    assert len(trading)==2516 and len(data['monthly'])==120
    assert dates.max()<=pd.Timestamp('2019-12-31')
    membership=json.loads((root/'membership_cloud_only.json').read_text())
    source=pd.DataFrame(data['source_audit'])
    assert len(source)==1440
    use=source[source.status=='retained']
    for r in use.to_dict('records'):
        signal=pd.Timestamp(r['signal_date'])+pd.Timedelta(hours=16)
        actual=pd.Timestamp(r['time']);observed=pd.Timestamp(r['observation_time'])
        assert actual<=observed<=signal-pd.Timedelta(days=7)
        assert (signal-actual).days<=62 and r['count']>0
    price=np.array(data['adjusted_close'],float)
    assert price.shape==(len(dates),len(data['sids'])) and len(set(data['sids']))==len(data['sids'])
    col={sid:i for i,sid in enumerate(data['sids'])}
    counts=[];budgets=[]
    for day,row in data['monthly'].items():
        assert day in dates.strftime('%Y-%m-%d')
        spy=set(membership['SPY'][day]['members']);chosen=[]
        assert sum(row['slots'].values())==15 and len(row['slots'])>=5
        for sector,picks in row['selected'].items():
            assert len(picks)<=row['slots'][sector] and len(picks)==len(set(picks))
            for sid in picks:
                assert sid in spy and sid in membership[sector][day]['members']
                assert sum(sid in rows[day]['members'] for s,rows in membership.items() if s!='SPY' and day in rows)==1
                q=data['quality_lineage'][day+'|'+sid]
                assert q['valid'] and all(valid_report(r,day+'T16:00:00') for r in q['lineage'])
                assert q['metric']==('roa' if sector in ('XLF','XLRE') else 'gpa_accr')
                chosen.append(sid)
        assert len(chosen)==len(set(chosen))
        records=row['selection_audit']
        assert {r['sid'] for r in records if r['selected']}==set(chosen)
        assert len(records)==len([r for r in data['quality_coverage'] if r['signal_date']==day])
        idx=dates.get_loc(pd.Timestamp(day))
        for case,book in row['books'].items():
            assert set(book)<=set(chosen) and sum(book.values())<=1+1e-10
            assert all(0<w<=.2+1e-12 for w in book.values())
            for sid in book:
                assert np.isfinite(price[idx-21:idx+1,col[sid]]).all()
            budget=row['budgets'][case];assert abs(sum(budget.values())-1)<1e-10
            budgets.extend(dict(signal_date=day,case=case,sector=s,weight=w) for s,w in budget.items())
        if day<'2015-01-01':assert row['books']['EN']==row['books']['EW']
        else:assert row['train_label_end']<row['model_asof']<=day
        counts.append(dict(signal_date=day,sectors=len(row['slots']),selected_names=len(chosen),
                           **{c+'_stock_budget':sum(b.values()) for c,b in row['books'].items()}))
    source.groupby(['etf','status'],dropna=False).agg(months=('signal_date','size'),min_age=('age_days','min'),max_age=('age_days','max'),min_members=('count','min'),max_members=('count','max')).reset_index().to_csv(out/'membership_coverage.csv',index=False)
    coverage=pd.DataFrame(data['quality_coverage']);coverage['year']=coverage.signal_date.str[:4]
    coverage.groupby(['year','sector','valid','reason']).size().rename('candidates').reset_index().to_csv(out/'quality_coverage.csv',index=False)
    pd.DataFrame(data['classification_audit']).to_csv(out/'classification_counts.csv',index=False)
    pd.DataFrame(counts).to_csv(out/'monthly_selection_counts.csv',index=False)
    pd.DataFrame(budgets).to_csv(out/'sector_budgets.csv',index=False)
    receipt=dict(status='PASS',months=120,sessions=2516,selected_sids=len(data['sids']),
                 accepted_member_sources=len(use),quality_candidates=len(coverage),valid_quality_candidates=int(coverage.valid.sum()),
                 minimum_common_names=min(r['selected_names'] for r in counts),
                 maximum_common_names=max(r['selected_names'] for r in counts),
                 caveat='Provider sector-ETF membership proxy with actual record dates. Publication and full constituent completeness not independently archived.')
    (out/'input_receipt.json').write_text(json.dumps(receipt,indent=2))
    return receipt
