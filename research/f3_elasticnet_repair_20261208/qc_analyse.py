"""Wait for native completions, audit within QC, expose only aggregates."""
import threading,time,json,traceback,hashlib
from QuantConnect.Research import QuantBook
from audit_analysis import run
from execution_input import load_frozen_input

f3_analysis_state={'status':'waiting_for_native'}

def f3_analyse_worker():
    global f3_accounts,f3_receipts,f3_aggregate,f3_account_texts,f3_receipt_texts
    try:
        while ml_run_state['status']=='running':time.sleep(20)
        assert ml_run_state['status']=='complete',str(ml_run_state)
        f3_accounts={};f3_receipts={};f3_account_texts={};f3_receipt_texts={}
        destination=f3_root/'accounts';destination.mkdir(exist_ok=True)
        for attempt in range(80):
            fresh=QuantBook();fresh.object_store.clear()
            for case in ('DV','EW','EN'):
                if case in f3_accounts:continue
                key=f'40681765/f3-en-v1/{case}.json';receipt_key=f'40681765/f3-en-v1/receipt_{case}.json'
                if not fresh.object_store.contains_key(key) or not fresh.object_store.contains_key(receipt_key):continue
                raw=fresh.object_store.read(key);official=fresh.object_store.read(receipt_key)
                f3_accounts[case]=json.loads(raw);f3_receipts[case]=json.loads(official)
                f3_account_texts[case]=raw;f3_receipt_texts[case]=official
                (destination/(case+'.json')).write_text(raw)
                (destination/('receipt_'+case+'.json')).write_text(official)
            if len(f3_accounts)==3:break
            f3_analysis_state.update(status='waiting_for_object_store',collected=sorted(f3_accounts),attempt=attempt)
            time.sleep(30)
        assert len(f3_accounts)==3,'Completed native accounts not yet visible in Research'
        f3_analysis_state.update(status='auditing_accounts',collected=sorted(f3_accounts))
        raw=load_frozen_input()
        assert hashlib.sha256(raw.encode()).hexdigest()==f3_manifest['execution_input_sha256']
        f3_aggregate=run(f3_input,f3_accounts,f3_receipts,input_text=raw,
                         source_sha256=f3_manifest['native_sha256'],account_texts=f3_account_texts,
                         receipt_texts=f3_receipt_texts,output_dir=f3_root/'results')
        f3_analysis_state.update(status='complete',audit_status=f3_aggregate['status'],result_rows=len(f3_aggregate['results']))
    except Exception:f3_analysis_state.update(status='failed',error=traceback.format_exc())
