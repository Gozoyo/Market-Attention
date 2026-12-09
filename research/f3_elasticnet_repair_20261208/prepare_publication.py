"""Publish an explicit allowlist; raw licensed inputs/accounts stay inside QC."""
from pathlib import Path
import hashlib, json, re

root=Path(__file__).resolve().parent
names=['.gitignore','README.md','report_zh.md','protocol.md','REPRODUCTION.md','references.md',
       'quality.py','selection.py','original_f3.py','model.py','main.py','metrics_base.py',
       'qc_data.py','verify_inputs.py','audit_analysis.py','qc_prepare_native.py','qc_driver.py',
       'qc_release.py','qc_analyse.py','qc_export.py','qc_recover.py','test_quality.py','test_allocation.py',
       'test_audit_analysis.py','build_report.py','plot_results.py','validate_package.py','prepare_publication.py',
       'manifest_frozen.json','data_summary.json','collection_failure_v1.json',
       'review/design_review.md','review/quality_contract_review.md','review/native_review.md',
       'audit/technical_amendments.md','audit/input_receipt.json','audit/membership_coverage.csv',
       'audit/quality_coverage.csv','audit/classification_counts.csv','audit/monthly_selection_counts.csv',
       'audit/sector_budgets.csv','audit/aggregate_export_receipt.json','audit/run_ledger.json',
       'audit/synthetic_tests.txt','audit/package_validation.json']
names += ['audit/receipt_'+c+'.json' for c in ['DV','EW','EN']]
names += ['results/'+n for n in ['aggregate_analysis.json','results.csv','effects.csv',
          'primary_sharpe_intervals.csv','annual_concentration.csv','quality_coverage.csv',
          'source_coverage.csv','primary_comparison.png','yearly_returns.png']]
names += ['inherited_model_diagnostics/'+n for n in ['README.md','receipt.json',
          'quarterly_coefficients.csv','diagnostic_summary.csv','coefficient_stability.csv']]
records=[]
for name in sorted(names):
    blob=(root/name).read_bytes()
    assert not any(x in name for x in ['cloud_only','frozen_payload','source_bundle','release_bundle','execution_input'])
    if not name.endswith('.png'):
        assert not re.search(r'github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{30,}',blob.decode('utf8')),name
    records.append(dict(path=name,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),
        git_blob_sha1=hashlib.sha1(f'blob {len(blob)}\0'.encode()+blob).hexdigest(),binary=name.endswith('.png')))
manifest=dict(scope='Sources, derived summaries, plots and audit receipts only; raw/provider inputs and full native accounts stay in QC.',
    directory='research/f3_elasticnet_repair_20261208',files=records,manifest_excludes_its_own_hash=True)
(root/'PUBLISH_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf8',newline='\n')
blob=(root/'PUBLISH_MANIFEST.json').read_bytes()
records.append(dict(path='PUBLISH_MANIFEST.json',bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),
    git_blob_sha1=hashlib.sha1(f'blob {len(blob)}\0'.encode()+blob).hexdigest(),binary=False))
(root/'publication_inventory.json').write_text(json.dumps(records,indent=2),encoding='utf8',newline='\n')
print(json.dumps(dict(files=len(records),bytes=sum(r['bytes'] for r in records))))
