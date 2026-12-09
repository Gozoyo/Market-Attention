"""Run inside the connected QC Research kernel after data acceptance."""
import hashlib,json,base64,zlib,time,traceback
from pathlib import Path
from verify_inputs import verify

def prepare_native(api,qb,data,root,sources,state):
    root=Path(root);pid=40681765;prefix=f'{pid}/f3-en-v1'
    state.update(stage='input_acceptance')
    accepted=verify(data,root)
    data_text=json.dumps(data,separators=(',',':'),allow_nan=False)
    full_sha=hashlib.sha256(data_text.encode()).hexdigest()
    execution={k:data[k] for k in ['version','parent_input_sha','dates','sids','symbols','adjusted_close','monthly']}
    execution['full_input_sha']=full_sha
    execution['monthly']={d:{k:r[k] for k in ['books','budgets','model_asof','train_label_end']} for d,r in data['monthly'].items()}
    raw=json.dumps(execution,separators=(',',':'),allow_nan=False)
    pin=hashlib.sha256(raw.encode()).hexdigest()
    assert qb.object_store.save(prefix+'/input_cloud_only.json',data_text)
    assert qb.object_store.save(prefix+'/execution_cloud_only.json',raw)
    payload=base64.b64encode(zlib.compress(raw.encode(),9)).decode()
    chunks=[payload[i:i+90000] for i in range(0,len(payload),90000)]
    native={f'frozen_payload_{i}.py':'PAYLOAD='+repr(c)+'\n' for i,c in enumerate(chunks)}
    loader='import base64,zlib\n'+''.join(f'from frozen_payload_{i} import PAYLOAD as P{i}\n' for i in range(len(chunks)))
    loader+='def load_frozen_input():\n    return zlib.decompress(base64.b64decode('+ '+'.join(f'P{i}' for i in range(len(chunks)))+')).decode("utf8")\n'
    native.update({'execution_input.py':loader,'main.py':sources['main.py']})
    existing=api.read_project_files(pid);assert existing.success,list(existing.errors)
    names={str(f.name) for f in existing.files}
    for name,source in native.items():
        state.update(stage='upload_native',file=name)
        made=api.update_project_file_content(pid,name,source) if name in names else api.add_project_file(pid,name,source)
        assert made.success,(name,list(made.errors))
        (root/name).write_text(source)
    manifest=dict(project_id=pid,full_input_sha256=full_sha,execution_input_sha256=pin,parent_input_sha256=data['parent_input_sha'],
                  source_sha256={n:hashlib.sha256(s.encode()).hexdigest() for n,s in sources.items()},
                  native_sha256={n:hashlib.sha256(s.encode()).hexdigest() for n,s in native.items()},
                  cloud_only_resources=[n for n in native if n!='main.py'],input_acceptance=accepted)
    (root/'manifest_frozen.json').write_text(json.dumps(manifest,indent=2))
    assert qb.object_store.save(prefix+'/manifest_frozen.json',json.dumps(manifest))
    state.update(stage='compiling')
    compile_result=api.create_compile(pid);assert compile_result.success,list(compile_result.errors)
    state.update(stage='prepared',compile_id=str(compile_result.compile_id),input_sha=pin,resources=len(native),accepted=accepted)
    return native,compile_result,pin,prefix+'/execution_cloud_only.json',manifest
