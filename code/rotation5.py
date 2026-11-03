"""Round 5 risk-control research (docs/14_round5_risk_research_protocol.md): version 4.1 with alternative risk layers,
per-stock stops and take-profit. The list and base weights are exactly version 4.1 (top 15 by 63-day dollar
volume, dollar-volume weights capped at 20%, held until rank passes 30, no per-stock switch).

risk (checked every day; trade only when the scale moves by more than 10 points of NAV):
  ("none",)                      scale 1
  ("vt", target, win)            min(lev, target / total vol of the portfolio over `win` days)
  ("dvt", target, win)           the same with downside vol sqrt(2 mean(min(r, 0)^2)) (semideviation, scaled
                                 so that it equals total vol for a symmetric distribution)
  ("tvt", up, down, win)         total-vol target `up` while SPY is in an up-trend, else `down`; up = None means
                                 no cap in an up-trend. trend_rule "sma200": SPY close above its 200-day mean,
                                 checked daily; "sma10m": month-end SPY close above the mean of the last 10
                                 month-end closes, checked at month ends only (Faber 2007)
  ("tdvt", up, down, win)        the same with downside vol
  ("cvt", target, win, q)        conditional targeting (Bongaerts, Kang & van Dijk 2020): cut to target / vol
                                 only while the portfolio's `win`-day vol is above the q-quantile of its own
                                 values over the previous 252 days; otherwise scale 1
  ("cvt", target, win, q, look)  the same with the quantile over the previous `look` days
  ("avt", target, win, thr)      cut to target / vol only while the `win`-day vol is above the fixed level thr
lev: largest scale allowed; above 1 the extra is a margin loan (engine borrow_spread).
stop (checked every day on held names; a stopped name goes to cash until the next monthly rebuild):
  ("none",) | ("trail", k): close below (1 - k) x highest close since entry | ("fixed", k): below (1 - k) x entry
tp: ("none",) | ("trim", g): close above (1 + g) x entry -> half of that name's weight to cash, once per month.
band: trade threshold of the risk layer (fraction of NAV); cap: largest base weight (default 3 / n = 20%)."""
import numpy as np

from rotation4 import BAND, Rotation4, _cap

V41 = dict(n=15, weight="dv", buffer=15, switch=("none",), recheck="M", dest="cash")


class Rotation5(Rotation4):
    family = "most-traded large caps + risk-layer variants, stops and take-profit"
    reproduction = "own design (round 5 research)"

    def __init__(self, name, rf, risk=("vt", 0.15, 21), lev=1.0, stop=("none",), tp=("none",), band=BAND, cap=None,
                 trend_rule="sma200", **kw):
        super().__init__(name, rf, vt=None, dd=False, **{**V41, **kw})
        self.risk, self.lev, self.stop, self.tp = tuple(risk), float(lev), tuple(stop), tuple(tp)
        self.band, self.cap, self.trend_rule = band, cap, trend_rule
        self.rules = self.__doc__

    def prepare(self, mkt):
        super().prepare(mkt)
        p = self.pn.P[:, self.spy]
        c = np.nancumsum(np.nan_to_num(p))
        self.sma200 = np.full(mkt.T, np.nan)
        self.sma200[199:] = (c[199:] - np.r_[0.0, c[:-200]]) / 200
        self.blocked, self.trimmed = set(), set()
        # Faber trend state, fixed at each month end
        me = self.me
        up = np.zeros(mkt.T, bool)
        for i in range(10, len(me)):
            t = me[i]
            state = p[t] > np.mean(p[me[i - 9:i + 1]])
            nxt = me[i + 1] if i + 1 < len(me) else mkt.T
            up[t:nxt] = state
        self.up10m = up

    def _rebuild(self, t):
        super()._rebuild(t)
        if self.cap is not None and self.weight == "dv":
            x = self.pn.dv63[t, self.lst]
            self.b = _cap(x / x.sum(), self.cap) * len(self.lst) / self.n

    def _trend_up(self, t):
        if self.trend_rule == "sma10m":
            return bool(self.up10m[t])
        return bool(self.pn.P[t, self.spy] > self.sma200[t])

    def _weights(self):
        w = np.zeros(self.mkt.N)
        w[self.lst] = self.b
        for j in self.blocked:
            w[j] = 0.0
        for j in self.trimmed - self.blocked:
            w[j] *= 0.5
        return w

    def _vol(self, t, win, down):
        r = self.pn.ret0[t - win + 1:t + 1] @ self.base
        if down:
            return float(np.sqrt(2 * np.mean(np.minimum(r, 0.0) ** 2)) * np.sqrt(252))
        return float(r.std(ddof=1) * np.sqrt(252))

    def _scale(self, t, nav):
        kind = self.risk[0]
        if kind == "none":
            return 1.0
        if kind == "avt":
            target, win, thr = self.risk[1:4]
            vol = self._vol(t, win, False)
            return 1.0 if vol <= thr else min(self.lev, target / vol)
        if kind == "cvt":
            target, win, q = self.risk[1:4]
            look = self.risk[4] if len(self.risk) > 4 else 252
            r = self.pn.ret0[max(t - look - win + 1, 1):t + 1] @ self.base
            c1, c2 = np.r_[0.0, np.cumsum(r)], np.r_[0.0, np.cumsum(r * r)]
            m1 = (c1[win:] - c1[:-win]) / win
            m2 = (c2[win:] - c2[:-win]) / win
            vols = np.sqrt(np.maximum(m2 - m1 * m1, 0.0) * win / (win - 1)) * np.sqrt(252)
            vol = vols[-1]
            if vol <= np.quantile(vols[:-1], q):
                return 1.0
            return self.lev if vol <= 0 else min(self.lev, target / vol)
        if kind in ("vt", "dvt"):
            target, win = self.risk[1], self.risk[2]
        else:
            up, down, win = self.risk[1:4]
            target = up if self._trend_up(t) else down
            if target is None:
                return self.lev
        vol = self._vol(t, win, kind in ("dvt", "tdvt"))
        return self.lev if vol <= 0 else min(self.lev, target / vol)

    def _checks(self, ctx):
        """New stops and trims among held names; True if the targets changed."""
        t, P = ctx.t, self.pn.P[ctx.t]
        changed = False
        for j in self.lst:
            if j in self.blocked or ctx.weights[j] <= 0:
                continue
            if self.stop[0] == "trail" and P[j] < (1 - self.stop[1]) * ctx.peak_px[j]:
                self.blocked.add(j)
                changed = True
            elif self.stop[0] == "fixed" and P[j] < (1 - self.stop[1]) * ctx.entry_px[j]:
                self.blocked.add(j)
                changed = True
            elif self.tp[0] == "trim" and j not in self.trimmed and P[j] > (1 + self.tp[1]) * ctx.entry_px[j]:
                self.trimmed.add(j)
                changed = True
        return changed

    def _decide(self, ctx):
        t = ctx.t
        self.navs.append(ctx.nav)
        full = (not self.started) or self.rebal[t]
        changed = False
        if full:
            self._rebuild(t)
            self.blocked, self.trimmed = set(), set()
            changed = True
        elif self._checks(ctx):
            changed = True
        if changed:
            self.base = self._weights()
        self.started = True
        s = self._scale(t, ctx.nav)
        if changed or abs(s - self.scale) > self.band:
            self.scale = s
            return self.base * s
        return None
