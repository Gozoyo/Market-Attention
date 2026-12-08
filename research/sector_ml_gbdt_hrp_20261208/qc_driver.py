"""Official QuantConnect SDK orchestration, executed in owned Research kernel.
No credentials. Durable submission intent, verified frozen code, no ambiguous retries.
"""
import threading, time, json, hashlib
from datetime import datetime, timezone
from System import String
from System.Collections.Generic import Dictionary

ML_PID=new_project_id
ML_PREFIX=f'{ML_PID}/ml-gh-v1'
ml_run_lock=threading.RLock()
ml_run_state={'status':'ready','completed':[],'active':None}
ml_run_events=[]
ml_run_thread=None

def ml_checked(r, label):
    if r is None or not r.success:
        raise RuntimeError(label+': '+str(list(r.errors or []) if r is not None else 'null'))
    return r

def ml_log(kind, **fields):
    e={'utc':datetime.now(timezone.utc).isoformat(),'event':kind,**fields}
    with ml_run_lock:
        ml_run_events.append(e)
        if not qb.object_store.save(ML_PREFIX+'/run_ledger.json',json.dumps(ml_run_events,separators=(',',':'))):
            raise RuntimeError('Durable ledger failure')
    return e

def ml_map(value):
    if value is None:return {}
    if isinstance(value,dict):return {str(k):str(v) for k,v in value.items()}
    if hasattr(value,'Keys'):return {str(k):str(value[k]) for k in value.Keys}
    return {str(x.Key):str(x.Value) for x in value}

def ml_verified_compile():
    for name,source in ml_sources.items():
        r=ml_checked(api.read_project_file(ML_PID,name),'verify source')
        if len(r.files)!=1 or r.files[0].code.replace('\r\n','\n')!=source:
            raise RuntimeError('Cloud source mismatch '+name)
    r=ml_checked(api.read_compile(ML_PID,ml_compile.compile_id),'read compile')
    if str(r.state) not in ('BUILD_SUCCESS','BuildSuccess'):
        raise RuntimeError('Build not successful: '+str(r.state))
    return str(r.compile_id)

def ml_job(case):
    return {'case':case,'start':'2010-01-01','end':'2019-12-31','input_key':ml_input_key,
            'input_sha':ml_input_sha,'output_key':ML_PREFIX+'/'+case+'.json'}

def ml_run_cases(cases):
    ml_run_state['status']='running'
    try:
        compile_id=ml_verified_compile()
        sources={n:hashlib.sha256(s.encode()).hexdigest() for n,s in ml_sources.items()}
        for case in cases:
            config=ml_job(case)
            name='MLGH_v1_'+case+'_2010_2019'
            existing=ml_checked(api.list_backtests(ML_PID,False),'list backtests')
            matches=[b for b in existing.backtests if str(b.name)==name]
            if matches:raise RuntimeError('Existing job; inspect rather than duplicate '+name)
            params=Dictionary[String,String]()
            for k,v in config.items():params.Add(k,v)
            ml_log('submission_intent',case=case,name=name,compile_id=compile_id,parameters=config,sources=sources)
            made=ml_checked(api.create_backtest(ML_PID,compile_id,name,params),'create backtest')
            bid=str(made.backtest_id)
            if not bid:raise RuntimeError('Missing backtest id; ambiguous submission')
            ml_log('submitted',case=case,backtest_id=bid,parameters=config)
            started=time.monotonic(); previous=None
            while True:
                r=ml_checked(api.read_backtest(ML_PID,bid,False),'read backtest')
                status=str(r.status)
                ml_run_state['active']={'case':case,'backtest_id':bid,'status':status,'progress':float(r.progress)}
                if status!=previous:
                    ml_log('status',**ml_run_state['active']);previous=status
                if r.completed or status=='Runtime Error':
                    if status!='Completed.' or str(r.error or ''):
                        raise RuntimeError('Native failed '+case+': '+status+' '+str(r.error or ''))
                    ps=getattr(r,'parameter_set',None)
                    observed=ml_map(getattr(ps,'value',getattr(ps,'Value',ps)))
                    if observed!=config:raise RuntimeError('Official parameter mismatch '+case)
                    logs=ml_checked(api.read_backtest_log(ML_PID,bid),'read log')
                    lines=[str(x).split('ML_RESULT ',1)[1] for x in logs.logs if 'ML_RESULT ' in str(x)]
                    if len(lines)!=1:raise RuntimeError('Missing unique native completion summary '+case)
                    summary=json.loads(lines[0])
                    if summary['case']!=case or summary['days']!=2516 or summary['rejects']:
                        raise RuntimeError('Native summary gate '+case)
                    receipt={'case':case,'backtest_id':bid,'name':name,'status':status,'compile_id':compile_id,
                             'parameters':observed,'source_sha256':sources,'statistics':ml_map(r.statistics),
                             'native_summary':summary,'logs':[str(x) for x in logs.logs],
                             'account_status':'awaiting_cloud_object_store_sync'}
                    if not qb.object_store.save(ML_PREFIX+'/receipt_'+case+'.json',json.dumps(receipt)):
                        raise RuntimeError('Receipt persistence failed')
                    ml_run_state['completed'].append(case)
                    ml_log('completed',case=case,backtest_id=bid,days=summary['days'],fills=summary['fills'])
                    break
                if time.monotonic()-started>5400:
                    raise TimeoutError('90-minute job guard; remote job left running for diagnosis')
                time.sleep(20)
        ml_run_state.update(status='complete',active=None)
        ml_log('queue_complete',cases=list(cases))
    except Exception as exc:
        ml_run_state.update(status='failed',error=repr(exc))
        try:ml_log('queue_failed',error=repr(exc))
        except Exception:pass

def ml_start_cases(cases):
    global ml_run_thread
    if ml_run_thread is not None:raise RuntimeError('Worker already created; inspect state')
    if not cases or any(c not in ('B','EW','G','H','IV') for c in cases) or len(set(cases))!=len(cases):
        raise ValueError('Invalid case list')
    if qb.object_store.contains_key(ML_PREFIX+'/run_ledger.json'):
        raise RuntimeError('Existing ledger; inspect before starting')
    ml_run_thread=threading.Thread(target=ml_run_cases,args=(list(cases),),daemon=True)
    ml_run_thread.start()
    return ml_run_state
