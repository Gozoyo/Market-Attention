"""Validate published aggregates/provenance; never requests or exposes raw data."""
from pathlib import Path
import json,hashlib,re
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((root/'manifest_frozen.json').read_text())
frozen={n:sha(root/n)==digest for n,digest in manifest['files'].items() if n not in manifest['cloud_only_generated_resources']}
assert all(frozen.values()),frozen
exports=json.loads((root/'audit/aggregate_export_receipt.json').read_text())['sha256']
assert all(sha(root/n)==digest for n,digest in exports.items())
results=pd.read_csv(root/'results/results.csv');assert len(results)==65
accepted=[];matched=0
periodmap={'2010_2019':'full_2010_2019_with_fallback','initialization_2010_2014':'initialization_2010_2014','forward_development_2015_2019':'primary_2015_2019_continuous'}
mapping={'return_net':('return_pct',100),'cagr_252':('cagr_252_pct',100),'sharpe_bil_proxy':('sharpe_bil',1),
         'max_drawdown':('maxdd_pct',100),'daily_volatility':('daily_vol_pct',100),
         'longest_calendar_days':('longest_calendar_days',1),'half_turnover_annualized':('half_turnover_annualized',1)}
for c in ['B','EW','G','H','IV']:
    a=json.loads((root/f'audit/native/{c}/receipt.json').read_text());o=json.loads((root/f'data/receipt_{c}.json').read_text())
    assert a['status']=='PASS_native_internal_account_and_frozen_policy' and o['status']=='Completed.'
    assert a['backtest_id']==o['backtest_id'] and a['official_receipt_sha256']==sha(root/f'data/receipt_{c}.json')
    assert a['frozen_manifest_sha256']==sha(root/'manifest_frozen.json')
    assert a['input_sha256']==manifest['input_sha']==o['parameters']['input_sha']
    assert a['daily_observations']==2516 and a['rejected_orders']==0 and a['unexplained_cash_days']==0
    m=pd.read_csv(root/f'audit/native/{c}/metrics.csv');z=results[results.case==c].set_index('period')
    for row in m.to_dict('records'):
        label=periodmap.get(str(row['period']),str(row['period']))
        for field,(column,multiplier) in mapping.items():
            assert np.isclose(row[field]*multiplier,z.loc[label,column],rtol=1e-10,atol=1e-8),(c,label,field)
            matched+=1
    accepted.append(c)
analysis=json.loads((root/'results/analysis_receipt.json').read_text())
assert analysis['analysis_sha256']==sha(root/'analysis.py')
assert analysis['base_analysis_sha256']==sha(root/'base_analysis.py')
for name,digest in analysis['outputs'].items():
    if (root/'results'/name).exists():assert sha(root/'results'/name)==digest,name
missing_links=[]
for filename in ['README.md','report_zh.md','references.md','REPRODUCTION.md','protocol.md']:
    text=(root/filename).read_text(encoding='utf8')
    for target in re.findall(r'\]\(([^)]+)\)',text):
        if not target.startswith(('http','mailto:','#')) and not (root/target.split('#')[0]).exists():missing_links.append((filename,target))
assert not missing_links,missing_links
record=dict(status='PASS_PUBLICATION_PACKAGE',frozen_local_files=len(frozen),cloud_only_resources_omitted=len(manifest['cloud_only_generated_resources']),
    exported_hashes_verified=len(exports),accepted_accounts=accepted,independent_metric_cells_matched=matched,
    result_rows=len(results),local_markdown_links_valid=True,
    scope='Aggregate/provenance validation only; raw native account audits were executed inside QC.')
(root/'audit/package_validation.json').write_text(json.dumps(record,indent=2),encoding='utf8',newline='\n')
print(json.dumps(record,indent=2))
