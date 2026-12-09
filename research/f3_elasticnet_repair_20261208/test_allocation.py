import unittest,random,math
from selection import slots_for,candidate_pools,select_common,ranked_budget,stock_book,bounded_dv

class AllocationProperties(unittest.TestCase):
    def test_random_feasible_slots_have_fixed_budget_and_minimum(self):
        rng=random.Random(585)
        for k in range(5,12):
            for _ in range(30):
                raw={str(i):rng.random()+.001 for i in range(k)}
                shares={s:v/sum(raw.values()) for s,v in raw.items()}
                available={s:rng.randint(3,30) for s in shares}
                actual=slots_for(shares,available)
                self.assertEqual(sum(actual.values()),15)
                self.assertTrue(all(1<=actual[s]<=available[s] for s in shares))
                self.assertEqual(actual,slots_for(dict(reversed(list(shares.items()))),available))

    def test_caps_never_create_or_reassign_missing_capital(self):
        actual=stock_book({'a':.6,'b':.4},{'a':3,'b':2},{'a':['x'],'b':['y','z']},{'x':90,'y':90,'z':10})
        self.assertAlmostEqual(actual['x'],.2)
        self.assertAlmostEqual(actual['y'],.2)
        self.assertAlmostEqual(actual['z'],.2)
        self.assertAlmostEqual(sum(actual.values()),.6)

    def test_unplaceable_single_stock_budget_stays_unallocated(self):
        self.assertEqual(bounded_dv({'x':100},.9),{'x':.2})
        self.assertEqual(bounded_dv({},.5),{})

    def test_tied_predictions_equal_weight(self):
        result=ranked_budget({str(i):.7 for i in range(9)})
        self.assertTrue(all(abs(v-1/9)<1e-12 for v in result.values()))

    def test_partial_ties_share_money_and_rank_transform_is_invariant(self):
        x={str(i):i//2 for i in range(9)}
        actual=ranked_budget(x)
        self.assertEqual(actual['0'],actual['1'])
        self.assertEqual(actual,ranked_budget({k:10*v+40 for k,v in x.items()}))
        self.assertAlmostEqual(sum(actual.values()),1)

    def test_bad_prediction_fails_instead_of_silent_cash_or_imputation(self):
        for bad in ({'a':1},dict(zip('abcde',[1,2,3,float('nan'),5]))):
            with self.assertRaises(ValueError):ranked_budget(bad)

    def test_no_arm_budget_can_change_common_list_or_retention(self):
        rows=[dict(sid=str(i),ticker=str(i),sector='XLK',dv=10-i) for i in range(4)]
        q={str(i):dict(valid=True,reason='valid',gpa=i,accr=i,roa=None) for i in range(4)}
        selected,audit=select_common({'XLK':1.},{'XLK':2},{'XLK':rows},q,['2'])
        saved={k:list(v) for k,v in selected.items()}
        stock_book({'XLK':0.},{'XLK':2},selected,{r['sid']:r['dv'] for r in rows})
        stock_book({'XLK':1.},{'XLK':2},selected,{r['sid']:r['dv'] for r in rows})
        self.assertEqual(selected,saved)
        self.assertIn('2',selected['XLK'])

    def test_missing_quality_never_gets_neutral_rank(self):
        rows=[dict(sid='bad',ticker='bad',sector='XLK',dv=1000),dict(sid='good',ticker='good',sector='XLK',dv=10)]
        q={'bad':dict(valid=False,reason='missing'), 'good':dict(valid=True,reason='valid',gpa=-1,accr=-2,roa=None)}
        picks,audit=select_common({'XLK':1.},{'XLK':2},{'XLK':rows},q,['bad'])
        self.assertEqual(picks['XLK'],['good'])
        self.assertIsNone(next(r for r in audit if r['sid']=='bad')['score'])
        picks,audit=select_common({'XLK':1.},{'XLK':2},{'XLK':[rows[0]]},q,['bad'])
        self.assertEqual(picks['XLK'],[]);self.assertEqual(len(audit),1)

    def test_roa_group_does_not_need_gross_profit_cashflow(self):
        rows=[dict(sid='a',ticker='a',sector='XLF',dv=100)]
        q={'a':dict(valid=True,reason='valid',gpa=None,accr=None,roa=-.1)}
        picks,audit=select_common({'XLF':1.},{'XLF':1},{'XLF':rows},q,[])
        self.assertEqual(picks['XLF'],['a']);self.assertEqual(audit[0]['score'],1)

    def test_share_class_dedup_preserves_only_more_liquid_class(self):
        rows=[dict(sid=str(i),ticker=('GOOG' if i==0 else 'GOOGL' if i==1 else str(i)),sector='s'+str(i//10),dv=100-i) for i in range(60)]
        shares,slots,pools=candidate_pools(rows)
        allids={r['sid'] for rs in pools.values() for r in rs}
        self.assertIn('0',allids);self.assertNotIn('1',allids)
        self.assertEqual(sum(slots.values()),15)
        self.assertTrue(all(len(pools[s])<=math.ceil(10*slots[s]/3) for s in pools))

if __name__=='__main__':unittest.main()
