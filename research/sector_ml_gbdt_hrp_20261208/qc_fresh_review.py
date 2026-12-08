"""Independent fresh QC Research session; all raw inputs/accounts stay in QC.
Inject gh_local_sources (source strings) and gh_final_manifest (hashes only).
No backtest submission or trading is performed by this review script.
"""
import sys,json,hashlib,threading,time,traceback,runpy,contextlib,io,zlib
from pathlib import Path
from QuantConnect.Research import QuantBook
import pandas as pd
gh_root=Path('/tmp/math585_ml_gh_fresh_review');gh_root.mkdir(exist_ok=True)
sys.path.insert(0,str(gh_root))
for name,text in gh_local_sources.items():
    dest=gh_root/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(text.encode())
native=api.read_project_files(40675207);assert native.success
for file in native.files:
    name=str(file.name)
    if name in gh_final_manifest['files']:
        text=str(file.code).replace('\r\n','\n')
        assert hashlib.sha256(text.encode()).hexdigest()==gh_final_manifest['files'][name],name
        (gh_root/name).write_bytes(text.encode())
for name,digest in gh_final_manifest['files'].items():
    assert hashlib.sha256((gh_root/name).read_bytes()).hexdigest()==digest,name
(gh_root/'manifest_frozen.json').write_text(json.dumps(gh_final_manifest,indent=2))
gh_qb=QuantBook();gh_input_text=gh_qb.object_store.read('40675207/ml-gh-v1/input.json')
assert hashlib.sha256(gh_input_text.encode()).hexdigest()==gh_final_manifest['input_sha']
gh_input=json.loads(gh_input_text);(gh_root/'input.json').write_bytes(gh_input_text.encode())
gh_parent_input=gh_qb.object_store.read('40672265/ml-abcd-v1/input.json')
parent=gh_root/'parent_data';parent.mkdir(exist_ok=True)
for case in ('B','EW'):(parent/f'{case}.json').write_bytes(gh_qb.object_store.read(f'40672265/ml-abcd-v1/{case}.json').encode())
gh_fresh_state={'status':'collecting','collected':[],'audited':[]}
def gh_fresh_review():
    try:
        data_dir=gh_root/'data';data_dir.mkdir(exist_ok=True);pending=set(['B','EW','G','H','IV'])
        deadline=time.monotonic()+3600
        while pending and time.monotonic()<deadline:
            fresh=QuantBook();fresh.object_store.clear()
            for case in sorted(pending.copy()):
                key=f'40675207/ml-gh-v1/{case}.json';rkey=f'40675207/ml-gh-v1/receipt_{case}.json'
                if not (fresh.object_store.contains_key(key) and fresh.object_store.contains_key(rkey)):continue
                raw=fresh.object_store.read(key);receipt=fresh.object_store.read(rkey)
                account=json.loads(raw);official=json.loads(receipt)
                assert account['case']==case and len(account['daily'])==2516 and official['status']=='Completed.'
                (data_dir/f'{case}.json').write_bytes(raw.encode());(data_dir/f'receipt_{case}.json').write_bytes(receipt.encode())
                pin=dict(case=case,output_key=key,raw_sha256=hashlib.sha256(raw.encode()).hexdigest(),
                    compressed_sha256=hashlib.sha256(zlib.compress(raw.encode(),9)).hexdigest(),
                    transport='QC ObjectStore -> QC Research only; no raw download')
                (data_dir/f'export_receipt_{case}.json').write_text(json.dumps(pin,indent=2))
                pending.remove(case);gh_fresh_state['collected'].append(case)
            if pending:time.sleep(45)
        if pending:raise TimeoutError('Cloud outputs unavailable: '+str(sorted(pending)))
        gh_fresh_state['status']='auditing'
        verified=runpy.run_path(str(gh_root/'audit/verify_inputs.py'))['verify'](gh_input,gh_parent_input)
        (gh_root/'audit/input_receipt.json').write_text(json.dumps(verified,indent=2))
        audit=runpy.run_path(str(gh_root/'audit/audit_native_result.py'),run_name='fresh_audit')
        for case in ['B','EW','G','H','IV']:
            previous=sys.argv
            try:
                sys.argv=['audit_native_result.py','--case',case,'--account',str(data_dir/f'{case}.json'),'--receipt',str(data_dir/f'receipt_{case}.json')]
                with contextlib.redirect_stdout(io.StringIO()) as captured:audit['main']()
                (gh_root/'audit'/f'console_{case}.txt').write_text(captured.getvalue());gh_fresh_state['audited'].append(case)
            finally:sys.argv=previous
        gh_fresh_state['status']='analyzing'
        result=runpy.run_path(str(gh_root/'analysis.py'))['run'](gh_root)
        gh_fresh_state['analysis_status']=result['status']
        receipts=json.loads((gh_root/'source_receipts.json').read_text())
        matrices={}
        for name,record in receipts.items():
            raw=QuantBook().object_store.read(record['object_store_key'])
            assert hashlib.sha256(raw.encode()).hexdigest()==record['sha256']
            matrices[name]=pd.read_csv(io.StringIO(raw),index_col=0,parse_dates=True,float_precision='round_trip')
        import model
        panel=model.build_features(matrices['feature_adjusted_close.csv'].drop(columns=['BIL']),matrices['feature_raw_dv.csv'])
        diagnostic=runpy.run_path(str(gh_root/'model_diagnostics.py'))['run'](gh_root,panel,gh_input)
        gh_fresh_state.update(status='complete',diagnostic_status=diagnostic)
    except Exception:gh_fresh_state.update(status='failed',error=traceback.format_exc())
gh_fresh_thread=threading.Thread(target=gh_fresh_review,daemon=True);gh_fresh_thread.start()
print('GH_FRESH_REVIEW_STARTED',gh_fresh_state)
