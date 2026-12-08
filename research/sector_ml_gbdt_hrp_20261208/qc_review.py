"""Cloud collector + independent account/input audits + five-arm analysis.
Provide gh_review_sources and execute in the same authorized QC Research kernel.
"""
import json,hashlib,threading,time,traceback,runpy,sys,contextlib,io,zlib
from pathlib import Path
from QuantConnect.Research import QuantBook
for name,text in gh_review_sources.items():
    dest=gh_root/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(text.encode())
gh_review_state={'status':'waiting_for_runs','collected':[],'audited':[]}
def gh_review():
    try:
        data_dir=gh_root/'data';data_dir.mkdir(exist_ok=True)
        pending=set(['B','EW','G','H','IV']);deadline=time.monotonic()+4*3600
        while pending and time.monotonic()<deadline:
            if ml_run_state['status']=='failed':raise RuntimeError(str(ml_run_state))
            fresh=QuantBook()
            for case in sorted(pending.copy()):
                key=f'{new_project_id}/ml-gh-v1/{case}.json';rkey=f'{new_project_id}/ml-gh-v1/receipt_{case}.json'
                if not (fresh.object_store.contains_key(key) and fresh.object_store.contains_key(rkey)):continue
                raw=fresh.object_store.read(key);receipt=fresh.object_store.read(rkey)
                account=json.loads(raw);official=json.loads(receipt)
                assert account['case']==case and len(account['daily'])==2516 and official['status']=='Completed.'
                (data_dir/f'{case}.json').write_bytes(raw.encode());(data_dir/f'receipt_{case}.json').write_bytes(receipt.encode())
                pin=dict(case=case,output_key=key,raw_sha256=hashlib.sha256(raw.encode()).hexdigest(),
                    compressed_sha256=hashlib.sha256(zlib.compress(raw.encode(),9)).hexdigest(),
                    transport='QC ObjectStore -> QC Research only; no raw download')
                (data_dir/f'export_receipt_{case}.json').write_text(json.dumps(pin,indent=2))
                pending.remove(case);gh_review_state['collected'].append(case)
            if pending:time.sleep(45)
        if pending:raise TimeoutError('Cloud account visibility timeout: '+str(pending))
        gh_review_state['status']='auditing'
        inputcheck=runpy.run_path(str(gh_root/'audit/verify_inputs.py'))
        parent=ml_fresh_qb.object_store.read('40672265/ml-abcd-v1/input.json')
        checked=inputcheck['verify'](gh_input,parent)
        (gh_root/'audit/input_receipt.json').write_text(json.dumps(checked,indent=2))
        audit=runpy.run_path(str(gh_root/'audit/audit_native_result.py'),run_name='gh_audit')
        for case in ['B','EW','G','H','IV']:
            previous=sys.argv
            try:
                sys.argv=['audit_native_result.py','--case',case,'--account',str(data_dir/f'{case}.json'),'--receipt',str(data_dir/f'receipt_{case}.json')]
                with contextlib.redirect_stdout(io.StringIO()) as captured:audit['main']()
                (gh_root/'audit'/f'console_{case}.txt').write_text(captured.getvalue())
                gh_review_state['audited'].append(case)
            finally:sys.argv=previous
        gh_review_state['status']='analyzing'
        analysis=runpy.run_path(str(gh_root/'analysis.py'),run_name='gh_analysis')
        result=analysis['run'](gh_root)
        gh_review_state.update(status='complete',analysis=result)
    except Exception:gh_review_state.update(status='failed',error=traceback.format_exc())
gh_review_thread=threading.Thread(target=gh_review,daemon=True);gh_review_thread.start()
print('GH_REVIEW_STARTED',gh_review_state)
