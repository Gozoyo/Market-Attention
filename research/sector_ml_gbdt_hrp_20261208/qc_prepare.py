"""Execute in authenticated QC Research, with gh_sources supplied by notebook.
Only source and derived summaries cross the interface; market data stay in QC.
"""
import sys,json,hashlib,threading,traceback,copy,importlib.util
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from QuantConnect import Language
gh_root=Path('/tmp/math585_ml_gh_v1');gh_root.mkdir(parents=True,exist_ok=True)
for name,source in gh_sources.items():
    dest=gh_root/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(source.encode())
sys.path.insert(0,str(gh_root))
def gh_import(name):
    spec=importlib.util.spec_from_file_location(name,gh_root/(name+'.py'))
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
gh_model=gh_import('model');gh_challengers=gh_import('challengers')
gh_prepare_state={'status':'running'}
def gh_prepare():
    global new_project_id,gh_input,gh_input_sha,gh_input_key,gh_input_text,gh_project,gh_manifest,gh_panel,gh_scores,gh_metadata,gh_risk_metadata
    try:
        oldraw=ml_fresh_qb.object_store.read('40672265/ml-abcd-v1/input.json')
        assert hashlib.sha256(oldraw.encode()).hexdigest()=='16553fc77e152f24d3b20a9a2b34ebbb1d9eda127a2cccd4753e381506d2f19d'
        gh_input=json.loads(oldraw)
        assert ml_close.index.max()==pd.Timestamp('2019-12-31') and ml_dv.index.max()==pd.Timestamp('2019-12-31')
        gh_panel=gh_model.build_features(ml_close.drop(columns=['BIL']),ml_dv)
        gh_scores,gh_metadata=gh_challengers.gbdt_predictions(gh_panel)
        prices=pd.DataFrame(gh_input['adjusted_close'],index=pd.to_datetime(gh_input['dates']),columns=gh_input['tickers'])
        risks,gh_risk_metadata=gh_challengers.causal_risk_budgets(prices,gh_input['signals'])
        for day,row in gh_input['signals'].items():
            row['risk']=risks[day]
            date=pd.Timestamp(day)
            if date in gh_scores.index.get_level_values(0):
                sc=gh_scores.xs(date)
                assert set(sc.index)==set(row['momentum'])
                row['gbdt']={str(k):float(v) for k,v in sc.score.items()}
                row['gbdt_asof']=str(sc.model_asof.iloc[0].date())
                row['gbdt_label_end']=str(sc.train_label_end.iloc[0].date())
        gh_input['gbdt_metadata']=gh_metadata;gh_input['risk_metadata']=gh_risk_metadata
        gh_input['version']='ml-gh-v1';gh_input['parent_input_sha256']=hashlib.sha256(oldraw.encode()).hexdigest()
        gh_input_text=json.dumps(gh_input,separators=(',',':'),allow_nan=False)
        gh_input_sha=hashlib.sha256(gh_input_text.encode()).hexdigest()
        creation=api.create_project('Math585 GBDT HRP frozen 2010-2019',Language.PYTHON,ml_org)
        assert creation.success, list(creation.errors)
        new_project_id=int(creation.projects[0].project_id)
        gh_input_key=f'{new_project_id}/ml-gh-v1/input.json'
        assert ml_fresh_qb.object_store.save(gh_input_key,gh_input_text)
        assert hashlib.sha256(ml_fresh_qb.object_store.read(gh_input_key).encode()).hexdigest()==gh_input_sha
        gh_project=dict(project_id=new_project_id,input_key=gh_input_key,input_sha256=gh_input_sha,
            created_utc=datetime.now(timezone.utc).isoformat(),parent_project_id=40672265,
            native_url=f'https://www.quantconnect.com/project/{new_project_id}',
            note='LEAN runtime version will be read from official run logs; B/EW reruns verify equivalence.')
        gh_manifest=dict(input_sha=gh_input_sha,files={k:hashlib.sha256(v.encode()).hexdigest() for k,v in gh_sources.items()},
            arms=['B','EW','G','H','IV'],primary_period='2015-2019',frozen_utc=datetime.now(timezone.utc).isoformat())
        for name,obj in [('project.json',gh_project),('manifest_frozen.json',gh_manifest)]:
            content=json.dumps(obj,indent=2);(gh_root/name).write_bytes(content.encode())
            assert ml_fresh_qb.object_store.save(f'{new_project_id}/ml-gh-v1/'+name,content)
        (gh_root/'input.json').write_bytes(gh_input_text.encode())
        gh_prepare_state.update(status='complete',project=gh_project,models=len(gh_metadata),signal_days=len(risks),
            libraries=gh_metadata[0]['libraries'],manifest=gh_manifest)
    except Exception:gh_prepare_state.update(status='failed',error=traceback.format_exc())
gh_prepare_thread=threading.Thread(target=gh_prepare,daemon=True);gh_prepare_thread.start()
print('GH_PREPARE_STARTED',gh_prepare_state)
