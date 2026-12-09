"""Resume frozen F3 account audit in a fresh QC Research kernel.

Read-only with respect to backtests: it never compiles, submits or changes the
strategy. Run only inside the original project's QC Research environment.
"""
from pathlib import Path
from QuantConnect.Research import QuantBook
import hashlib, json, sys, base64, zlib

PREFIX='40681765/f3-en-v1'
ROOT=Path('/tmp/f3_elasticnet_repair_v1')
CASES=('DV','EW','EN')
f3_qb=QuantBook()
f3_qb.object_store.clear()  # refresh local cache; cloud objects remain intact

def cloud_text(key):
    if not f3_qb.object_store.contains_key(key):
        raise FileNotFoundError('Missing frozen QC Object Store object: '+key)
    return f3_qb.object_store.read(key)

f3_manifest=json.loads(cloud_text(PREFIX+'/manifest_frozen.json'))
f3_input_text=cloud_text(PREFIX+'/input_cloud_only.json')
execution_text=cloud_text(PREFIX+'/execution_cloud_only.json')
assert hashlib.sha256(f3_input_text.encode()).hexdigest()==f3_manifest['full_input_sha256']
assert hashlib.sha256(execution_text.encode()).hexdigest()==f3_manifest['execution_input_sha256']
f3_input=json.loads(f3_input_text)

for name,sha in f3_manifest['source_sha256'].items():
    path=ROOT/name
    if not path.exists():raise FileNotFoundError('Missing frozen Research source: '+str(path))
    assert hashlib.sha256(path.read_text().encode()).hexdigest()==sha,name
sys.path.insert(0,str(ROOT))
from audit_analysis import run

f3_accounts={};f3_receipts={};f3_account_texts={};f3_receipt_texts={}
for case in CASES:
    raw=cloud_text(PREFIX+'/'+case+'.json')
    receipt=cloud_text(PREFIX+'/receipt_'+case+'.json')
    f3_accounts[case]=json.loads(raw);f3_receipts[case]=json.loads(receipt)
    f3_account_texts[case]=raw;f3_receipt_texts[case]=receipt

f3_aggregate=run(f3_input,f3_accounts,f3_receipts,input_text=execution_text,
    source_sha256=f3_manifest['native_sha256'],account_texts=f3_account_texts,
    receipt_texts=f3_receipt_texts,output_dir=ROOT/'results')
f3_analysis_state=dict(status='complete',audit_status=f3_aggregate['status'],
    result_rows=len(f3_aggregate['results']),recovered_from_cloud_archive=True)
print('F3_RECOVERED_AUDIT',f3_analysis_state)
public_names=[
    'manifest_frozen.json','data_summary.json','collection_failure_v1.json',
    'audit/input_receipt.json','audit/membership_coverage.csv',
    'audit/quality_coverage.csv','audit/classification_counts.csv',
    'audit/monthly_selection_counts.csv','audit/sector_budgets.csv',
    'results/aggregate_analysis.json','results/results.csv','results/effects.csv',
    'results/primary_sharpe_intervals.csv','results/annual_concentration.csv',
    'results/quality_coverage.csv','results/source_coverage.csv']
public_files={name:(ROOT/name).read_text() for name in public_names}
for case in CASES:
    sanitized=dict(f3_receipts[case])
    logs=sanitized.pop('logs')
    sanitized['logs_sha256']=hashlib.sha256(json.dumps(logs).encode()).hexdigest()
    sanitized['logs_count']=len(logs)
    sanitized['engine_lines']=[line for line in logs if 'LEAN Engine' in line]
    sanitized['account_status']=f3_aggregate['status']
    public_files['audit/receipt_'+case+'.json']=json.dumps(sanitized,indent=2)
public_files['audit/run_ledger.json']=cloud_text(PREFIX+'/run_ledger.json')
public_files['audit/aggregate_export_receipt.json']=json.dumps(dict(
    status=f3_aggregate['status'],
    scope='Aggregate results and provenance only; full native ledgers and provider inputs stay in QC.',
    sha256={n:hashlib.sha256(t.encode()).hexdigest() for n,t in public_files.items()}),indent=2)
encoded=base64.b64encode(zlib.compress(json.dumps(public_files).encode(),9)).decode()
print('F3_PUBLIC_EXPORT_BEGIN'+encoded+'F3_PUBLIC_EXPORT_END')
