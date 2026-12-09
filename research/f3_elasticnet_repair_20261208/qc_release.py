"""Owned-kernel native release. Call only after reviewing input receipt.

Inputs in notebook globals: api, f3_qb, f3_root, f3_sources, f3_input,
f3_collect_state. Exact account inputs stay on QC infrastructure.
"""
import threading,time,traceback
from qc_prepare_native import prepare_native

f3_release_state={'stage':'ready'}

def f3_prepare_release():
    global ml_sources,ml_compile,ml_input_sha,ml_input_key,f3_manifest,qb,new_project_id
    try:
        assert f3_collect_state['stage']=='complete'
        qb=f3_qb;new_project_id=40681765
        ml_sources,ml_compile,ml_input_sha,ml_input_key,f3_manifest=prepare_native(api,qb,f3_input,f3_root,f3_sources,f3_release_state)
        for _ in range(60):
            result=api.read_compile(new_project_id,ml_compile.compile_id)
            assert result.success,list(result.errors)
            if str(result.state) in ('BUILD_SUCCESS','BuildSuccess'):
                f3_release_state.update(stage='ready_for_native',compile_id=str(ml_compile.compile_id));return
            if 'ERROR' in str(result.state).upper():raise ValueError('Compile failed '+str(result))
            time.sleep(5)
        raise TimeoutError('Compile still pending. Do not submit duplicate build.')
    except Exception:f3_release_state.update(stage='failed',error=traceback.format_exc())

def f3_submit_native():
    assert f3_release_state['stage']=='ready_for_native'
    exec(compile(f3_sources['qc_driver.py'],'qc_driver.py','exec'),globals())
    return ml_start_cases(['DV','EW','EN'])
