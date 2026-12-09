"""Export only accepted aggregate results and sanitized provenance through Research UI."""
import base64, hashlib, json, zlib

assert f3_analysis_state['status'] == 'complete', str(f3_analysis_state)
assert f3_aggregate['status'] == 'PASS_NATIVE_F3_REPAIR_EN_ANALYSIS'
public_names = [
    'manifest_frozen.json', 'data_summary.json', 'collection_failure_v1.json',
    'audit/input_receipt.json', 'audit/membership_coverage.csv',
    'audit/quality_coverage.csv', 'audit/classification_counts.csv',
    'audit/monthly_selection_counts.csv', 'audit/sector_budgets.csv',
    'results/aggregate_analysis.json', 'results/results.csv', 'results/effects.csv',
    'results/primary_sharpe_intervals.csv', 'results/annual_concentration.csv',
    'results/quality_coverage.csv', 'results/source_coverage.csv',
]
public_files = {name: (f3_root/name).read_text() for name in public_names}
for case in ('DV', 'EW', 'EN'):
    receipt = dict(f3_receipts[case])
    logs = receipt.pop('logs')
    receipt['logs_sha256'] = hashlib.sha256(json.dumps(logs).encode()).hexdigest()
    receipt['logs_count'] = len(logs)
    receipt['engine_lines'] = [line for line in logs if 'LEAN Engine' in line]
    receipt['account_status'] = 'PASS_NATIVE_F3_REPAIR_EN_ANALYSIS'
    public_files['audit/receipt_'+case+'.json'] = json.dumps(receipt, indent=2)
public_files['audit/run_ledger.json'] = f3_qb.object_store.read('40681765/f3-en-v1/run_ledger.json')
public_files['audit/aggregate_export_receipt.json'] = json.dumps({
    'status': f3_aggregate['status'],
    'scope': 'Aggregate results and provenance only; no raw prices, provider financial rows or account ledgers.',
    'sha256': {name:hashlib.sha256(value.encode()).hexdigest() for name,value in public_files.items()},
}, indent=2)
public_encoded = base64.b64encode(zlib.compress(json.dumps(public_files).encode(), 9)).decode()
print('F3_PUBLIC_EXPORT_BEGIN'+public_encoded+'F3_PUBLIC_EXPORT_END')
