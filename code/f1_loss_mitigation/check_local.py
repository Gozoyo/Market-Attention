"""Check the research invariants that don't require LEAN or vendor data."""
from datetime import date, timedelta
from math import log, sqrt
from pathlib import Path
import sys
import numpy as np
from scipy.special import ndtr

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "qc/f1_loss_mitigation"))
from hedge_rules import target_count, stock_delta_cut
from option_surface import constant_maturity
from signals import Percentile, evaluate, weighted_correlation


def main():
    start = date(2012,1,1)
    trial = Percentile()
    for i in range(252):
        assert trial.observe(start+timedelta(days=i), i) is None
    assert trial.observe(start+timedelta(days=252), 210.) is True
    assert evaluate("X1", {"M1":True,"M3":None}) is None
    assert evaluate("X2_ALL", {"M1":True,"M3":True,"M4":False,"M5":True}) is True
    x = np.arange(21)
    assert abs(weighted_correlation(np.column_stack((x,x*4)), [.7,.3])-1) < 1e-12
    assert abs(weighted_correlation(np.column_stack((x,-x*4)), [.7,.3])+1) < 1e-12
    assert weighted_correlation(np.column_stack((x,x*float("nan"))), [.7,.3]) is None

    spot, vol = 4000., .25
    quotes = {}
    for days in (28,32):
        t = days/365
        for strike in np.arange(3350,4150,10):
            d1 = log(spot/strike)/(vol*sqrt(t)) + .5*vol*sqrt(t)
            d2 = d1-vol*sqrt(t)
            call = spot*ndtr(d1)-strike*ndtr(d2)
            put = call-spot+strike
            quotes.setdefault(days,{})[strike] = {
                "C": (call-.02,call+.02), "P": (put-.02,put+.02)}
    stats = constant_maturity(spot, quotes)
    analytical_prob = ndtr((log(.9) + .5 * vol**2 * 30/365)/(vol*sqrt(30/365)))
    assert abs(stats["O2"]) < 1e-5, stats
    assert abs(stats["O3"]-analytical_prob) < .01, (stats, analytical_prob)
    assert constant_maturity(spot, {28:quotes[28]}) == {}
    qty = target_count("put","monthly",1e7,500,5,1.2,.8,0,10000)
    assert qty > 0 and qty*(500+.65) <= 10000
    assert abs(stock_delta_cut(-.25, 100, 1e7, 500, 1.)-.125) < 1e-12
    print("Checked availability, weighted correlation, surface economics, and hedge sizing")


if __name__ == "__main__":
    main()
