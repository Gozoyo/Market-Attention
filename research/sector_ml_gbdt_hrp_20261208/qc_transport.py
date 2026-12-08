"""Keep SHA-identical input inside QC using native project resource modules.
No raw market data are exported. gh_new_main and gh_transport_source supplied.
"""
import base64,zlib,hashlib,json,ast,threading
from pathlib import Path
assert hashlib.sha256(gh_input_text.encode()).hexdigest()==gh_input_sha
encoded=base64.b64encode(zlib.compress(gh_input_text.encode(),9)).decode()
chunks=[encoded[i:i+90000] for i in range(0,len(encoded),90000)]
resources={f'frozen_payload_{i}.py':'PAYLOAD='+repr(chunk)+'\n' for i,chunk in enumerate(chunks)}
loader='import base64,zlib\n'+''.join(f'from frozen_payload_{i} import PAYLOAD as P{i}\n' for i in range(len(chunks)))
loader+='def load_frozen_input():\n    return zlib.decompress(base64.b64decode('+ '+'.join(f'P{i}' for i in range(len(chunks)))+')).decode("utf8")\n'
resources['execution_input.py']=loader
gh_sources['main.py']=gh_new_main
ml_sources={n:gh_sources[n] for n in ['main.py','policy.py','model.py']}
ml_sources.update(resources)
for name,source in ml_sources.items():
    existing=api.read_project_files(new_project_id);assert existing.success
    found=name in [str(f.name) for f in existing.files]
    result=api.update_project_file_content(new_project_id,name,source) if found else api.add_project_file(new_project_id,name,source)
    assert result.success,(name,list(result.errors))
    dest=gh_root/name;dest.write_bytes(source.encode())
(gh_root/'audit/initial_manifest.json').write_text(json.dumps(gh_manifest,indent=2))
gh_manifest['files'].update({name:hashlib.sha256(source.encode()).hexdigest() for name,source in ml_sources.items()})
gh_manifest['cloud_only_generated_resources']=list(resources)
gh_manifest['technical_amendment']='Exact original input bytes embedded inside QC; no financial change; before successful native run.'
(gh_root/'manifest_frozen.json').write_text(json.dumps(gh_manifest,indent=2))
assert qb.object_store.save(f'{new_project_id}/ml-gh-v1/manifest_frozen.json',json.dumps(gh_manifest,indent=2))
ml_compile=api.create_compile(new_project_id);assert ml_compile.success
print('GH_TRANSPORT_COMPILED',str(ml_compile.compile_id),'resource_files',len(resources),'original_sha',gh_input_sha)

def gh_start_transport_queue():
    global ml_run_state,ml_run_thread
    failed_ids={'b103d8d9499f65fcd06f55a401bc472f','a5874ad6d06f8b39faa9e4aad6f61b21'}
    for bid in failed_ids:
        failed=ml_checked(api.read_backtest(ML_PID,bid,False),'verify prior initialization failure')
        assert str(failed.status)=='Runtime Error' and 'During the algorithm initialization' in str(failed.error)
        assert 'was not found in the current project' in str(failed.error)
    source=gh_sources['qc_driver.py'];node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='ml_run_cases')
    function='\n'.join(source.splitlines()[node.lineno-1:node.end_lineno])
    old="if matches:raise RuntimeError('Existing job; inspect rather than duplicate '+name)"
    new="""if matches:
                if case!='B' or {str(b.backtest_id) for b in matches} != {'b103d8d9499f65fcd06f55a401bc472f','a5874ad6d06f8b39faa9e4aad6f61b21'}:
                    raise RuntimeError('Unexpected preexisting job '+name)
                ml_log('technical_transport_retry',case=case,reason='Same input SHA; compressed project resource transport')"""
    assert old in function;exec(compile(function.replace(old,new),'qc_transport.py:runner','exec'),globals())
    ml_log('transport_amendment_start',source_sha256=hashlib.sha256(gh_transport_source.encode()).hexdigest(),
        input_sha=gh_input_sha,compile_id=str(ml_compile.compile_id),failed_ids=sorted(failed_ids))
    ml_run_state={'status':'ready','completed':[],'active':None}
    ml_run_thread=threading.Thread(target=ml_run_cases,args=(['B','EW','G','H','IV'],),daemon=True)
    ml_run_thread.start();return ml_run_state
