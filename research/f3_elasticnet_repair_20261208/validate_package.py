"""Validate exported audit artifacts against exact QC hashes before publication."""
from pathlib import Path
import hashlib, json
import pandas as pd

root=Path(__file__).resolve().parent
digest=lambda b: hashlib.sha256(b).hexdigest()
export=json.loads((root/'audit/aggregate_export_receipt.json').read_text())
for name,sha in export['sha256'].items():
    assert digest((root/name).read_text(encoding='utf8').encode())==sha, 'Export mismatch: '+name
manifest=json.loads((root/'manifest_frozen.json').read_text())
for name,sha in manifest['source_sha256'].items():
    assert digest((root/name).read_text(encoding='utf8').encode())==sha, 'Frozen source changed: '+name
assert digest((root/'main.py').read_text(encoding='utf8').encode())==manifest['native_sha256']['main.py']
a=json.loads((root/'results/aggregate_analysis.json').read_text())
assert a['status']=='PASS_NATIVE_F3_REPAIR_EN_ANALYSIS'
assert a['pre2015_EN_EW_identical'] is True
assert a['native_input_sha256']==manifest['execution_input_sha256']
assert a['full_input_sha256']==manifest['full_input_sha256']
assert len(a['results'])==39 and len(a['effects'])==26 and len(a['primary_sharpe_intervals'])==4
for case in ('DV','EW','EN'):
    r=json.loads((root/f'audit/receipt_{case}.json').read_text())
    assert r['status']=='Completed.' and r['account_status']==a['status']
    assert r['native_summary']['days']==2516 and r['native_summary']['rejects']==0
    assert r['parameters']['input_sha']==manifest['execution_input_sha256']
    assert r['source_sha256']==manifest['native_sha256']
    provenance=a['provenance'][case]
    assert r['backtest_id']==provenance['backtest_id']
    assert r['compile_id']==provenance['compile_id']
    assert provenance['input_sha256']==manifest['execution_input_sha256']
    assert provenance['source_sha256']==manifest['native_sha256']
    assert a['audit'][case]['status']=='PASS'
metrics=pd.read_csv(root/'results/results.csv')
assert len(metrics)==39 and set(metrics.case)=={'DV','EW','EN'}
assert (metrics.select_dtypes('number').notna().all()).all()
for name in ('results','effects','primary_sharpe_intervals'):
    observed=pd.read_csv(root/f'results/{name}.csv',keep_default_na=False)
    expected=pd.DataFrame(a[name]).fillna('')
    pd.testing.assert_frame_equal(observed,expected,check_dtype=False,rtol=1e-12,atol=1e-12)
out=dict(status='PASS',exported_files=len(export['sha256']),frozen_source_files=len(manifest['source_sha256']),
    cases=3,sessions_per_case=2516,metrics_rows=39,effect_rows=26,interval_rows=4,
    scope='Export integrity, frozen source identity, accepted native receipts and complete aggregate tables.')
(root/'audit/package_validation.json').write_text(json.dumps(out,indent=2),encoding='utf8',newline='\n')
print(json.dumps(out))
