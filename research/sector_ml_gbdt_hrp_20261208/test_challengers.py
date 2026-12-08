import unittest
import numpy as np
import pandas as pd
from challengers import cap_weights,risk_weights,causal_risk_budgets,gbdt_predictions
from model import build_features,FEATURES

class RiskFixtures(unittest.TestCase):
    def test_cap_redistribution(self):
        a=cap_weights(dict(zip('ABCDE',[.6,.1,.1,.1,.1])))
        np.testing.assert_allclose(a,[.25,.1875,.1875,.1875,.1875])
    def test_inverse_variance_and_two_asset_hrp(self):
        rng=np.random.default_rng(58510)
        r=pd.DataFrame(rng.normal(size=(126,2))*[1,2],columns=['A','B'])
        w,_=risk_weights(r,'H',cap=1.)
        iv,_=risk_weights(r,'IV',cap=1.)
        np.testing.assert_allclose(list(w.values()),list(iv.values()),rtol=1e-12)
    def test_column_order_and_equal_covariance(self):
        rng=np.random.default_rng(2);q,_=np.linalg.qr(rng.normal(size=(126,5))-0.1)
        # Center then orthonormalize to obtain exact sample identity covariance.
        q,_=np.linalg.qr(q-q.mean(axis=0));r=pd.DataFrame(q,columns=list('ABCDE'))
        a,_=risk_weights(r,'H');b,_=risk_weights(r[list('EDCBA')],'H')
        np.testing.assert_allclose(list(a.values()),list(b.values()),atol=1e-12)
        np.testing.assert_allclose(list(a.values()),np.ones(5)/5,atol=1e-12)
    def test_future_prices_do_not_change_past_budgets(self):
        rng=np.random.default_rng(2);dates=pd.bdate_range('2009-01-01',periods=300)
        c=pd.DataFrame(100*np.exp(np.cumsum(rng.normal(0,.01,(300,5)),axis=0)),index=dates,columns=list('ABCDE'))
        day=str(dates[200].date());s={day:{'momentum':dict.fromkeys(c.columns,0.)}}
        a,_=causal_risk_budgets(c,s);c.iloc[201:]*=10;b,_=causal_risk_budgets(c,s)
        self.assertEqual(a,b)
    def test_missing_covariance_is_rejected(self):
        r=pd.DataFrame(np.random.default_rng(1).normal(size=(126,5)))
        r.iloc[1,1]=np.nan
        with self.assertRaises(ValueError):risk_weights(r)

class SupervisedFixture(unittest.TestCase):
    def test_future_label_perturbation_and_purged_folds(self):
        dates=pd.bdate_range('2009-01-01','2015-06-30');rng=np.random.default_rng(7)
        c=pd.DataFrame(100*np.exp(np.cumsum(rng.normal(0,.01,(len(dates),6)),axis=0)),index=dates,columns=['SPY','A','B','C','D','E'])
        dv=pd.DataFrame(1e7,index=dates,columns=c.columns)
        panel=build_features(c,dv);a,ma=gbdt_predictions(panel)
        changed=panel.copy();changed.loc[changed.label_end>='2015-01-01','y_excess21']+=10
        b,mb=gbdt_predictions(changed)
        np.testing.assert_array_equal(a.loc[:'2015-03-31','score'],b.loc[:'2015-03-31','score'])
        for m in ma:
            self.assertLess(m['train_label_end'],m['model_asof'])
            for f in m['folds']:self.assertLess(f['train_label_end'],f['validation_signal_start'])

if __name__=='__main__':unittest.main(verbosity=2)
