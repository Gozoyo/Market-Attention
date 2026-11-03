"""Backtest-overfitting statistics used in rounds 3-4. All inputs are training-period daily returns.

cscv_pbo   Bailey, Borwein, Lopez de Prado & Zhu (2017): split the days into S blocks, use every
           half of the blocks to pick a configuration and the other half to rank it; PBO is the
           share of splits where the pick lands below the median out of sample.
dsr        Bailey & Lopez de Prado (2014) deflated Sharpe ratio.
effective_n  participation ratio of the eigenvalues of the return correlation matrix: roughly how
           many independent bets the trials represent.
spa        Hansen (2005) superior-predictive-ability test of "the best trial beats the benchmark",
           stationary bootstrap (Politis & Romano 1994)."""
import itertools
from statistics import NormalDist

import numpy as np

N01 = NormalDist()
GAMMA = 0.5772156649


def sharpe_cols(R):
    sd = R.std(0, ddof=1)
    return np.where(sd > 0, R.mean(0) / np.where(sd > 0, sd, 1), 0.0)


def cscv_pbo(R, S=10, select=None):
    """R: T x K daily (excess) returns. select(R_train) -> chosen column (default: best Sharpe).
    Returns (pbo, logits, oos_rank_quantiles, chosen columns)."""
    T, K = R.shape
    blocks = np.array_split(np.arange(T), S)
    select = select or (lambda X: int(np.argmax(sharpe_cols(X))))
    logits, quant, chosen = [], [], []
    for comb in itertools.combinations(range(S), S // 2):
        tr = np.concatenate([blocks[i] for i in comb])
        te = np.concatenate([blocks[i] for i in range(S) if i not in comb])
        j = select(R[tr])
        sh_te = sharpe_cols(R[te])
        w = (sh_te < sh_te[j]).sum() + 0.5 * ((sh_te == sh_te[j]).sum() - 1)   # mid-rank, 0..K-1
        q = (w + 1) / (K + 1)
        logits.append(np.log(q / (1 - q)))
        quant.append(q)
        chosen.append(j)
    logits = np.array(logits)
    return float((logits <= 0).mean()), logits, np.array(quant), chosen


def dsr(ret, trial_sharpes_daily, n_trials):
    """ret: daily returns of the chosen strategy; trial_sharpes_daily: Sharpe (daily units) of all
    trials. Returns the deflated Sharpe ratio and the expected maximum Sharpe under the null."""
    r = np.asarray(ret)
    sr = r.mean() / r.std(ddof=1)
    T = len(r)
    z = (r - r.mean()) / r.std(ddof=0)
    g3, g4 = (z ** 3).mean(), (z ** 4).mean()
    v = np.var(trial_sharpes_daily, ddof=1)
    sr0 = np.sqrt(v) * ((1 - GAMMA) * N01.inv_cdf(1 - 1 / n_trials) + GAMMA * N01.inv_cdf(1 - 1 / (n_trials * np.e)))
    den = np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
    return {"sharpe_ann": sr * np.sqrt(252), "n_trials": n_trials, "sr0_ann": sr0 * np.sqrt(252),
            "psr_vs_0": N01.cdf(sr * np.sqrt(T - 1) / den), "dsr": N01.cdf((sr - sr0) * np.sqrt(T - 1) / den)}


def effective_n(R):
    """K^2 / sum(eigenvalue^2) of the K x K correlation matrix, computed through the T x T Gram matrix."""
    Z = (R - R.mean(0)) / (R.std(0) + 1e-12)
    T, K = Z.shape
    G = (Z @ Z.T) / T
    ev = np.linalg.eigvalsh(G)
    return float(K ** 2 / (ev ** 2).sum())


def stationary_indices(T, B, p, rng):
    """B x T index paths of the stationary bootstrap with mean block length 1/p."""
    idx = np.empty((B, T), dtype=np.int64)
    idx[:, 0] = rng.integers(0, T, B)
    new = rng.random((B, T)) < p
    jump = rng.integers(0, T, (B, T))
    for t in range(1, T):
        idx[:, t] = np.where(new[:, t], jump[:, t], (idx[:, t - 1] + 1) % T)
    return idx


def spa(D, B=500, p=0.1, seed=7, chunk=2000):
    """D: T x K performance differentials (strategy minus benchmark, daily). H0: no trial beats the
    benchmark. Returns the consistent SPA p-value, the statistic and the best trial."""
    rng = np.random.default_rng(seed)
    T, K = D.shape
    D = D.astype(np.float32)
    dbar = D.mean(0)
    idx = stationary_indices(T, B, p, rng)
    boot = np.empty((B, K), dtype=np.float32)
    for b in range(B):
        for c0 in range(0, K, chunk):
            boot[b, c0:c0 + chunk] = D[idx[b], c0:c0 + chunk].mean(0)
    omega = np.sqrt(T) * boot.std(0, ddof=1) + 1e-12
    tstat = np.sqrt(T) * dbar / omega
    stat = max(0.0, float(tstat.max()))
    keep = tstat >= -np.sqrt(2 * np.log(np.log(T)))
    mu_c = np.where(keep, dbar, 0.0)
    tb = (np.sqrt(T) * (boot - mu_c) / omega).max(1)
    pval = float((np.maximum(tb, 0) >= stat).mean())
    return {"spa_p": pval, "stat": stat, "best": int(np.argmax(tstat)), "best_t": float(tstat.max())}
