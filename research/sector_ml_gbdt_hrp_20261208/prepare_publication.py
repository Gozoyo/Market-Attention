"""Explicit public-artifact allowlist; no raw/provider/account files permitted."""
from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parent
names=['.gitignore','README.md','report_zh.md','protocol.md','REPRODUCTION.md','references.md','transport_amendment.md',
       'model.py','policy.py','main.py','challengers.py','analysis.py','base_analysis.py','model_diagnostics.py',
       'plot_results.py','build_report.py','validate_package.py','test_challengers.py','test_analysis.py',
       'qc_prepare.py','qc_driver.py','qc_resume_sync.py','qc_transport.py','qc_review.py','qc_fresh_review.py',
       'project.json','manifest_frozen.json','source_receipts.json','prepare_publication.py',
       'audit/audit_native_result.py','audit/verify_inputs.py','audit/initial_main.py','audit/initial_manifest.json',
       'audit/synthetic_tests.txt','audit/official_completions.json','audit/input_receipt.json',
       'audit/aggregate_export_receipt.json','audit/package_validation.json']
for c in ['B','EW','G','H','IV']:
    names.extend([f'data/receipt_{c}.json',f'audit/native/{c}/receipt.json',f'audit/native/{c}/metrics.csv'])
names.extend('results/'+n for n in ['results.csv','effects.csv','primary_sharpe_intervals.csv','control_reproduction.json',
    'control_difference_explanation.json','analysis_receipt.json','prediction_summary.csv','prediction_monthly_aggregates.csv',
    'gbdt_quarterly_summary.csv','gbdt_fit_metadata.json','risk_allocation_summary.csv','monthly_concentration.csv',
    'average_sector_budgets.csv','primary_comparison.png','yearly_returns.png'])
records=[]
for n in sorted(names):
    p=root/n;blob=p.read_bytes()
    assert not (n.startswith('frozen_payload') or n in ['input.json','close.csv','execution_input.py'])
    if p.suffix!='.png':
        text=blob.decode('utf8')
        assert not re.search(r'github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{30,}',text),n
    records.append(dict(path=n,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),
        git_blob_sha1=hashlib.sha1(f'blob {len(blob)}\0'.encode()+blob).hexdigest(),binary=p.suffix=='.png'))
manifest=dict(scope='Sources, derived summaries, plots and audit receipts only; raw market data and full native ledgers stay in QC.',
    directory='research/sector_ml_gbdt_hrp_20261208',files=records,manifest_excludes_its_own_hash=True)
(root/'PUBLISH_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf8',newline='\n')
p=root/'PUBLISH_MANIFEST.json';blob=p.read_bytes()
records.append(dict(path=p.name,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),
    git_blob_sha1=hashlib.sha1(f'blob {len(blob)}\0'.encode()+blob).hexdigest(),binary=False))
(root/'publication_inventory.json').write_text(json.dumps(records,indent=2),encoding='utf8',newline='\n')
print(json.dumps(dict(files=len(records),total_bytes=sum(r['bytes'] for r in records),images=sum(r['binary'] for r in records))))
