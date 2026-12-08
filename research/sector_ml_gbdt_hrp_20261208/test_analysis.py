import unittest
import numpy as np
from analysis import paired_bootstrap,CONTRAST,sharpe
from audit.verify_inputs import independent_risk
from challengers import risk_weights
import pandas as pd

class AnalysisChecks(unittest.TestCase):
    def test_five_identical_accounts_have_zero_effect(self):
        x=.001+.01*np.sin(np.arange(100)/4)
        rows=paired_bootstrap(np.repeat(x[:,None],5,axis=1),np.zeros(100),21,40)
        for r in rows:
            self.assertAlmostEqual(r['delta_sharpe'],0)
            self.assertAlmostEqual(r['simultaneous_lower'],0)
            self.assertAlmostEqual(r['simultaneous_upper'],0)
    def test_five_account_contrast_order(self):
        t=np.arange(140);r=np.column_stack([.001+.0001*j+(.01+.001*j)*np.sin(t/(4+j)) for j in range(5)])
        rf=np.repeat(.00005,len(t))
        rows=paired_bootstrap(r,rf,21,80)
        np.testing.assert_allclose([z['delta_sharpe'] for z in rows],CONTRAST@sharpe(r,rf[:,None]))
        self.assertEqual([z['contrast'] for z in rows],['G-B','G-EW','H-EW','H-B','H-IV'])
    def test_independent_risk_replay_with_binding_cap(self):
        rng=np.random.default_rng(12)
        r=pd.DataFrame(rng.normal(size=(126,9))*np.arange(1,10),columns=list('ABCDEFGHI'))
        for method in ('H','IV'):
            a,_=risk_weights(r,method);b=independent_risk(r,method)
            np.testing.assert_allclose(list(a.values()),list(b.values()),atol=1e-12)
            self.assertAlmostEqual(max(a.values()),.25)

if __name__=='__main__':unittest.main(verbosity=2)
