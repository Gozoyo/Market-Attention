"""Constant-maturity SPXW downside signals from synchronized European quotes."""
from math import exp, log, sqrt
import numpy as np
from scipy.optimize import LinearConstraint, brentq, minimize
from scipy.special import ndtr


def implied_vol(price, fwd, strike, disc, maturity):
    def error(vol):
        sigma = vol * sqrt(maturity)
        d1 = log(fwd / strike) / sigma + sigma / 2
        return disc * (strike * ndtr(sigma - d1) - fwd * ndtr(-d1)) - price

    try:
        vol = brentq(error, 0.001, 3.0)
        return vol, float(ndtr(log(strike / fwd) / (vol * sqrt(maturity))
                               - vol * sqrt(maturity) / 2))
    except ValueError:
        return None


def slice_signals(spot, days, quotes):
    """quotes = {strike: {"C": (bid,ask), "P": (bid,ask)}} from one minute."""
    maturity = days / 365.
    clean = {}
    for strike, legs in quotes.items():
        good = {key: (bid, ask) for key, (bid, ask) in legs.items()
                if 0 < bid <= ask and (ask - bid) <= max(0.5, .25 * (ask + bid) / 2)}
        if good:
            clean[strike] = good
    paired = [(k, sum(q["C"])/2 - sum(q["P"])/2)
              for k, q in sorted(clean.items()) if .98*spot <= k <= 1.02*spot and len(q) == 2]
    if len(paired) < 4:
        return None
    strikes, differences = map(np.asarray, zip(*paired))
    # Fit C-P = D(F-K); use centering for conditioning.
    beta, alpha = np.polyfit(strikes - spot, differences, 1)
    disc = -float(beta)
    if not exp(-.12*maturity) <= disc <= exp(.03*maturity):
        # Microstructure may make unconstrained discount noisy. Bound D to a
        # wide, frozen range; still infer F from contemporaneous parity.
        disc = float(np.clip(disc, exp(-.12*maturity), exp(.03*maturity)))
        alpha = np.median(differences + disc * (strikes-spot))
    fwd = spot + alpha / disc
    if not .97*spot <= fwd <= 1.04*spot or np.median(abs(differences-disc*(fwd-strikes))) > 1.5:
        return None

    rows = []
    for k, q in sorted(clean.items()):
        if not .83*fwd <= k <= 1.03*fwd:
            continue
        if k < fwd and "P" in q:
            bid, ask = q["P"]
        elif k >= fwd and "C" in q:
            bid, ask = (p + disc*(k-fwd) for p in q["C"])
        else:
            continue
        rows.append((k/fwd, bid/(disc*fwd), ask/(disc*fwd)))
    if len(rows) < 12:
        return None
    x, bid, ask = np.asarray(rows).T
    midpoint = (bid + ask) / 2
    # Clip slope to [0,1] and impose nondecreasing slopes on normalized puts.
    # Each feasible fit is a convex put-price function with a valid discrete CDF.
    slopes = np.diff(np.eye(len(x)), axis=0) / np.diff(x)[:,None]
    lower, upper = np.maximum(x-1, 0), x
    mass = 1 / np.maximum((ask-bid) / 2, .15/(disc*fwd))
    mass /= mass.max()
    # Optimize in index points rather than in fractions of the forward.
    # Start from quoted mids clipped to the pointwise no-arbitrage bounds.
    factor = disc*fwd
    mid_points = midpoint*factor
    initial = np.clip(mid_points, lower*factor, upper*factor)
    fit = minimize(lambda p: np.sum(((p-mid_points)*mass)**2),
                   initial,
                   jac=lambda p: 2*(p-mid_points)*mass**2,
                   method="SLSQP", bounds=list(zip(lower*factor, upper*factor)),
                   constraints=(LinearConstraint(slopes/factor, 0, 1),
                                LinearConstraint(np.diff(slopes/factor, axis=0), 0, np.inf)),
                   options={"maxiter": 100, "ftol": 1e-9})
    prob = None
    if fit.success:
        p = fit.x / factor
        quote_error = np.maximum(bid-p, np.maximum(p-ask, 0)) * disc*fwd
        j = int(np.searchsorted(x,.90,side="right"))-1
        slope = slopes @ p
        # Require adjacent strikes on each side at a reasonable spacing.
        if (0 <= j < len(x)-1 and x[j+1]-x[j] <= .035 and np.median(quote_error) <= .50
                and slope.min() >= -1e-6 and slope.max() <= 1+1e-6
                and np.diff(slope).min() >= -1e-6):
            prob = float(np.clip(slope[j], 0, 1))

    iv = [implied_vol(p*disc*fwd, fwd, k*fwd, disc, maturity) for k,p in zip(x,midpoint)]
    valid = [(k, v, delta) for k, entry in zip(x,iv) if entry is not None for v,delta in [entry]]
    atm = down = None
    if len(valid) >= 4:
        strikes, vols, deltas = np.asarray(valid).T
        if strikes[0] <= 1 <= strikes[-1]:
            atm = float(np.interp(1., strikes, vols))
        # Choose nearest straddling 25-delta quotes by strike, avoiding extrapolation.
        pairs = [(i, j) for i,j in zip(range(len(deltas)-1),range(1,len(deltas)))
                 if deltas[i] <= .25 <= deltas[j] and deltas[j] > deltas[i]]
        if pairs:
            i,j = min(pairs, key=lambda ij: (deltas[ij[1]]-deltas[ij[0]], abs(strikes[ij[0]]-.95)))
            down = float(np.interp(.25, deltas[[i,j]], vols[[i,j]]))
    return atm, down, prob


def constant_maturity(spot, by_days):
    keys = sorted(d for d in by_days if 14 <= d <= 50)
    lo, hi = [d for d in keys if d <= 30], [d for d in keys if d >= 30]
    if not lo or not hi:
        return {}
    a,b = lo[-1],hi[0]
    left = slice_signals(spot,a,by_days[a])
    right = left if a == b else slice_signals(spot,b,by_days[b])
    if left is None or right is None:
        return {}
    weight = 0. if a == b else (30-a)/(b-a)
    result = {}
    if None not in (*left[:2],*right[:2]):
        vols = [sqrt(((1-weight)*a*l*l + weight*b*r*r)/30) for l,r in zip(left[:2],right[:2])]
        result["O2"] = vols[1] - vols[0]
    if left[2] is not None and right[2] is not None:
        result["O3"] = (1-weight)*left[2] + weight*right[2]
    return result
