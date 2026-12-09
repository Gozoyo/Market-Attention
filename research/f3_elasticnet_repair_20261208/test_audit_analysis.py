"""Independent numerical and cash-flow fixtures, no market data required."""
import copy,unittest,json
import numpy as np
import pandas as pd
from audit_analysis import paired_bootstrap,audit_cash,verify_execution_payload,digest
from metrics_base import account_frames,drawdown_details,period_metrics,sharpe

def fixture():
    # Buy11shares @50. Nextday3-for2split leaves0.5share paid @34,
    # then16shares earn a$1cashdividend. Sell6shares @35 onthirdsession.
    fills=[dict(date='2010-01-04',ticker='AAA',sid='AAA SID',quantity=11,price=50,fee=.55,notional=550,order_id=1,event_id=1),
           dict(date='2010-01-06',ticker='AAA',sid='AAA SID',quantity=-6,price=35,fee=.21,notional=210,order_id=2,event_id=2)]
    actions=[dict(kind='split',date='2010-01-05',sid='AAA SID',factor=2/3,type='SplitOccurred',post_split_security_price=34,post_split_quantity=16),
             dict(kind='dividend',date='2010-01-05',sid='AAA SID',quantity=16,distribution=1)]
    daily=[]
    for day,q,p,cash,fees in [('2010-01-04',11,50,449.45,.55),('2010-01-05',16,34,482.45,.55),('2010-01-06',10,35,692.24,.76)]:
        h={'AAA SID':dict(sid='AAA SID',ticker='AAA',quantity=q,price=p,value=q*p)}
        daily.append(dict(date=day,nav=cash+q*p,cash=cash,equity=q*p,bil=0,holdings=h,fees=fees,funding=0,scale=1,accounting_error=0))
    return dict(initial_cash=1000,daily=daily,fills=fills,corporate_actions=actions)

class CashAuditTests(unittest.TestCase):
    def test_split_dividend_fills_cash_bridge(self):
        a=fixture();d,f=account_frames(a);r=audit_cash(a,d,f)
        self.assertEqual(r['fractional_split_events'],1)
        self.assertLess(r['max_cash_bridge_error_usd'],1e-8)

    def test_missing_split_cash_is_rejected(self):
        a=fixture();a['corporate_actions'][0].pop('post_split_security_price');d,f=account_frames(a)
        with self.assertRaisesRegex(ValueError,'split cash-in-lieu'):audit_cash(a,d,f)

    def test_double_liquidation_is_rejected(self):
        a=fixture();a['fills'][1].update(quantity=-17,notional=595,fee=.595)
        a['daily'][-1]['fees']=1.145;d,f=account_frames(a)
        with self.assertRaisesRegex(ValueError,'short position'):audit_cash(a,d,f)

    def test_fictitious_cash_gain_is_rejected(self):
        a=fixture();a['daily'][-1]['cash']+=10;a['daily'][-1]['nav']+=10;d,f=account_frames(a)
        with self.assertRaisesRegex(ValueError,'Unexplained cash flow'):audit_cash(a,d,f)

    def test_wrong_fee_despite_consistent_daily_total_is_rejected(self):
        a=fixture();a['fills'][1]['fee']=.1;a['daily'][-1]['fees']=.65
        a['daily'][-1]['cash']+=.11;a['daily'][-1]['nav']+=.11;d,f=account_frames(a)
        with self.assertRaisesRegex(ValueError,'not charged10bp'):audit_cash(a,d,f)

    def test_changed_quantity_despite_balanced_nav_is_rejected(self):
        a=fixture();r=a['daily'][-1];r['holdings']['AAA SID']['quantity']=9;r['holdings']['AAA SID']['value']=315
        r['equity']=315;r['nav']-=35;d,f=account_frames(a)
        with self.assertRaisesRegex(ValueError,'Quantity bridge'):audit_cash(a,d,f)

    def test_weekend_financing_uses_calendar_days(self):
        a=fixture();a['initial_cash']=500
        a['daily']=a['daily'][:1];a['fills']=a['fills'][:1];a['corporate_actions']=[]
        r=a['daily'][0];r['date']='2010-01-08';r['cash']=-50.55;r['nav']=499.45;a['fills'][0]['date']=r['date']
        end=copy.deepcopy(r);end['date']='2010-01-11';charge=50.55*.05*3/365
        end['cash']-=charge;end['nav']-=charge;end['funding']=charge;a['daily'].append(end)
        d,f=account_frames(a);result=audit_cash(a,d,f);self.assertLess(result['max_cash_bridge_error_usd'],1e-8)

class MetricTests(unittest.TestCase):
    def test_equal_high_recovers_then_new_drawdown_is_censored(self):
        nav=pd.Series([90,100,99,95],index=pd.to_datetime(['2010-01-04','2010-01-05','2010-01-06','2010-01-12']))
        r=drawdown_details(nav,100,'2010-01-01')
        self.assertAlmostEqual(r['maxdd_pct'],10)
        self.assertEqual(r['longest_calendar_days'],7)
        self.assertTrue(r['longest_censored']);self.assertEqual(r['longest_peak_date'],'2010-01-05')

    def test_return_and_turnover_use_actual_prior_nav(self):
        a=fixture();d,f=account_frames(a);rf=pd.Series(0.,index=d.index)
        r=period_metrics(d,f,rf,'X','partial','2010-01-05','2010-01-06')
        self.assertAlmostEqual(r['return_pct'],(1042.24/999.45-1)*100)
        self.assertAlmostEqual(r['half_turnover_annualized'],210/(2*1026.45)*126)
        self.assertFalse(r['initial_deployment_in_period'])

    def test_identical_accounts_have_zero_two_contrasts(self):
        r=np.random.default_rng(7).normal(.0002,.01,252);x=np.repeat(r[:,None],3,axis=1)
        rows=paired_bootstrap(x,np.zeros(252),21,replicates=200)
        for row in rows:
            self.assertEqual(row['delta_sharpe'],0);self.assertEqual(row['simultaneous_lower'],0)
            self.assertTrue(row['degenerate_zero_contrast']);self.assertEqual(row['family_size'],2)

    def test_contrasts_are_difference_of_account_sharpes(self):
        rng=np.random.default_rng(3);x=rng.normal(.0002,.01,(252,3));rf=rng.normal(.00003,.00001,252)
        rows=paired_bootstrap(x,rf,21,replicates=200)
        s=sharpe(x,rf[:,None]);self.assertAlmostEqual(rows[0]['delta_sharpe'],s[2]-s[1])
        self.assertAlmostEqual(rows[1]['delta_sharpe'],s[2]-s[0])
        self.assertEqual(rows,paired_bootstrap(x,rf,21,replicates=200))

    def test_nonpaired_arrays_are_rejected(self):
        with self.assertRaisesRegex(ValueError,'shape'):paired_bootstrap(np.zeros((100,2)),np.zeros(100),21)

class PayloadTests(unittest.TestCase):
    def setUp(self):
        self.data=dict(version='v1',parent_input_sha='parent',dates=['2010-01-04'],sids=['A SID'],symbols={'A SID':'A'},
                       adjusted_close=[[5]],monthly={'2010-01-04':dict(books={'EW':{'A SID':.5}},budgets={'EW':{'XLK':1}},
                       model_asof=None,train_label_end=None,selection_audit=['not needed for execution'])},
                       quality_lineage={'private':'stays in QC'},bil_prices=[90])
        self.payload={k:copy.deepcopy(self.data[k]) for k in ('version','parent_input_sha','dates','sids','symbols','adjusted_close')}
        self.payload['monthly']={day:{k:r[k] for k in ('books','budgets','model_asof','train_label_end')}
                                 for day,r in self.data['monthly'].items()}
        self.payload['full_input_sha']=digest(json.dumps(self.data,separators=(',',':'),allow_nan=False))

    def test_stripped_payload_remains_bound_to_full_input(self):
        text=json.dumps(self.payload);actual,full=verify_execution_payload(self.data,text)
        self.assertEqual(actual,digest(text));self.assertEqual(full,self.payload['full_input_sha'])

    def test_changed_quality_lineage_breaks_full_hash(self):
        self.data['quality_lineage']['private']='altered'
        with self.assertRaisesRegex(ValueError,'full input SHA'):verify_execution_payload(self.data,json.dumps(self.payload))

    def test_changed_execution_price_cannot_hide_behind_full_hash(self):
        self.payload['adjusted_close'][0][0]=6
        with self.assertRaisesRegex(ValueError,'mismatch adjusted_close'):verify_execution_payload(self.data,json.dumps(self.payload))

if __name__=='__main__':unittest.main()
