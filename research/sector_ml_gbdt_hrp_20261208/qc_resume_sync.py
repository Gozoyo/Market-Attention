"""One-time recovery for a verified pre-trading ObjectStore sync failure.
Financial source, compile and inputs stay unchanged. Preserve the original ledger.
"""
import ast,hashlib,threading
GH_FAILED_ID='b103d8d9499f65fcd06f55a401bc472f'
failed=ml_checked(api.read_backtest(ML_PID,GH_FAILED_ID,False),'verify failed attempt')
assert str(failed.status)=='Runtime Error' and 'During the algorithm initialization' in str(failed.error)
assert 'was not found in the current project' in str(failed.error)
prop=api.get_object_store_properties(ml_org,gh_input_key)
assert prop.success and QuantBook().object_store.contains_key(gh_input_key)
assert hashlib.sha256(QuantBook().object_store.read(gh_input_key).encode()).hexdigest()==gh_input_sha
source=gh_sources['qc_driver.py'];tree=ast.parse(source)
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='ml_run_cases')
function='\n'.join(source.splitlines()[node.lineno-1:node.end_lineno])
old="if matches:raise RuntimeError('Existing job; inspect rather than duplicate '+name)"
new="""if matches:
                if case!='B' or len(matches)!=1 or str(matches[0].backtest_id)!=GH_FAILED_ID:
                    raise RuntimeError('Unapproved duplicate existing job '+name)
                ml_log('technical_retry_verified_initialization_failure',case=case,failed_backtest_id=GH_FAILED_ID,
                       reason='ObjectStore input now visible and exact SHA confirmed; no strategy change')"""
assert old in function
exec(compile(function.replace(old,new),'qc_resume_sync.py:verified_runner','exec'),globals())
ml_log('sync_recovery_start',failed_backtest_id=GH_FAILED_ID,
       recovery_source_sha256=hashlib.sha256(gh_recovery_source.encode()).hexdigest())
ml_run_state={'status':'ready','completed':[],'active':None}
ml_run_thread=threading.Thread(target=ml_run_cases,args=(['B','EW','G','H','IV'],),daemon=True)
ml_run_thread.start()
print('GH_RECOVERY_STARTED',ml_run_state)
