"""Round 7 stock long-short line: rulebook section 3 (two lines, money flow, red / green colours, three states).

Pure Python, no numpy; the same code runs locally and on QC.
- EMA, ATR, slope, ER, the box and the three-state machine use code copied unchanged from V1R (v1r/regimes.py, v1r/model.py),
  with the parameters of the fixed V1R reference version (ATR14, ER20/0.25, balanced, 300 warm-up bars); only the fast and slow line periods are replaced by f / s.
- Added in this file: the CMF money flow (replaceable by an OBV money flow), and the five-step red / green rule of section 3.2.
- The defaults of LineParams are rulebook v1; when tuning, change LineParams only, not the V1R code.
"""
from collections import deque
from dataclasses import dataclass, replace

from .v1r.model import Bar, Config
from .v1r.regimes import Indicators, RegimeMachine

# Numbers fixed in section 3.2 (v1)
K_FAST = 1.0          # fast line: a price more than 1.0 A away from the line sets the colour directly
K_SLOW = 1.5          # slow line: 1.5 A
SLOPE_UP = 0.10       # ③ slope > 0.10
SLOPE_DOWN = -0.10    # ④ slope < -0.10
CMF_IN = 0.0          # ③ CMF > 0
CMF_OUT = -0.05       # ④ CMF < -0.05

FAST_GRID = (10, 12, 15, 20)
SLOW_GRID = (40, 50, 60)


@dataclass(frozen=True)
class LineParams:
    """The tunable part of section 3. Defaults = rulebook v1."""
    k_fast: float = K_FAST
    k_slow: float = K_SLOW
    slope_up: float = SLOPE_UP
    slope_down: float = SLOPE_DOWN
    flow_in: float = CMF_IN
    flow_out: float = CMF_OUT
    flow: str = 'cmf'               # 'cmf' or 'obv'
    flow_fast_n: int = 0            # 0 = follow the fast line period f
    flow_slow_n: int = 0            # 0 = follow the slow line period s
    color_confirm: int = 1          # how many days in a row steps ③④ must hold before the colour changes (①② take effect the same day)
    confirmation: str = 'balanced'  # confirmation mode of the V1R state machine: 'balanced' or 'fast'
    box: bool = True                # whether to use V1R's box (always range while in a box)


V1_LINE = LineParams()


def money_flow_multiplier(high, low, close):
    """The day's money-flow multiplier: close at the high = 1, close at the low = -1, 0 when high equals low."""
    if high > low:
        return ((close - low) - (high - close)) / (high - low)
    return 0.0


class CMF:
    """Chaikin money flow CMF(n) = sum over n days of (multiplier x volume) / sum of volume over n days. None until the window is full."""

    def __init__(self, n):
        if n < 1:
            raise ValueError('CMF window must be positive')
        self.n = n
        self.flow = deque(maxlen=n)
        self.vol = deque(maxlen=n)

    def update(self, high, low, close, volume):
        self.flow.append(money_flow_multiplier(high, low, close) * volume)
        self.vol.append(volume)
        if len(self.vol) < self.n:
            return None
        total = sum(self.vol)
        return sum(self.flow) / total if total > 0 else 0.0


class OBVFlow:
    """OBV money flow: over n days (volume of up-close days - volume of down-close days) / sum of volume over n days; between -1 and 1, the same scale as CMF."""

    def __init__(self, n):
        if n < 1:
            raise ValueError('OBV window must be positive')
        self.n = n
        self.flow = deque(maxlen=n)
        self.vol = deque(maxlen=n)
        self.prev = None

    def update(self, high, low, close, volume):
        sign = 0 if self.prev is None else (1 if close > self.prev else -1 if close < self.prev else 0)
        self.prev = close
        self.flow.append(sign * volume)
        self.vol.append(volume)
        if len(self.vol) < self.n:
            return None
        total = sum(self.vol)
        return sum(self.flow) / total if total > 0 else 0.0


def line_color(close, line, atr, slope, cmf, k, previous, slope_up=SLOPE_UP, slope_down=SLOPE_DOWN,
               flow_in=CMF_IN, flow_out=CMF_OUT):
    """The five-step rule of section 3.2, checked in order. Returns (colour, the step that fired, 1-5); (previous, 0) when inputs are missing."""
    if line is None or atr is None or atr <= 0 or slope is None or cmf is None:
        return previous, 0
    if close >= line + k * atr:
        return 'red', 1
    if close <= line - k * atr:
        return 'green', 2
    if slope > slope_up and cmf > flow_in:
        return 'red', 3
    if slope < slope_down or cmf < flow_out:
        return 'green', 4
    return previous, 5


@dataclass(slots=True)
class LineDay:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    valid: bool
    ready: bool                 # the V1R state machine is ready (after the 300 warm-up bars)
    fast: float | None
    slow: float | None
    atr: float | None
    er: float | None
    fast_slope: float | None    # (fast line today - fast line 5 days ago) / A
    slow_slope: float | None
    cmf_fast: float | None      # money flow paired with the fast line (v1 = CMF(f))
    cmf_slow: float | None      # money flow paired with the slow line (v1 = CMF(s))
    fast_color: str             # red / green / neutral
    slow_color: str
    fast_rule: int              # which step fired (0 = inputs missing)
    slow_rule: int
    v1r_fast_color: str         # V1R's original slope-only colour, for comparison only
    v1r_slow_color: str
    regime: str | None          # up / range / down; None during warm-up
    prior_regime: str | None
    reason: str
    up_votes: int
    down_votes: int
    trend_id: int
    trend_start: str | None
    trend_price: float | None
    trend_atr: float | None
    box_active: bool


def make_config(fast=12, slow=50, confirmation='balanced'):
    """Parameters of the fixed V1R reference version; only the fast and slow line periods (and the confirmation mode) change."""
    return Config(fast=fast, slow=slow, atr_period=14, er_period=20, er_threshold=.25,
                  confirmation=confirmation, color_threshold=.10, min_bars=300)


class _Colour:
    """Colour state of one line; handles "steps ③④ must hold n days in a row before the colour changes"."""

    def __init__(self, confirm):
        self.color = 'neutral'
        self.confirm = confirm
        self.pending = None
        self.count = 0

    def step(self, new, rule):
        if self.confirm > 1 and rule in (3, 4) and new != self.color:
            if self.pending == new:
                self.count += 1
            else:
                self.pending, self.count = new, 1
            if self.count >= self.confirm:
                self.color = new
                self.pending, self.count = None, 0
            return self.color
        self.color = new
        self.pending, self.count = None, 0
        return self.color


class StockLine:
    """The long-short line of one stock; feed one adjusted daily bar per day."""

    def __init__(self, fast=12, slow=50, sid='X', params=V1_LINE):
        self.p = params
        self.cfg = make_config(fast, slow, params.confirmation)
        self.sid = sid
        self.ind = Indicators(self.cfg)
        self.machine = RegimeMachine(self.cfg)
        flow = CMF if params.flow == 'cmf' else OBVFlow
        if params.flow not in ('cmf', 'obv'):
            raise ValueError('flow must be cmf or obv')
        self.flow_fast = flow(params.flow_fast_n or fast)
        self.flow_slow = flow(params.flow_slow_n or slow)
        self.cf = _Colour(params.color_confirm)
        self.cs = _Colour(params.color_confirm)
        self.last_cf = None
        self.last_cs = None

    def update(self, date, o, h, l, c, v):
        p = self.p
        bar = Bar(date, self.sid, o, h, l, c, v)
        x = self.ind.update(bar)
        if not p.box and x.box_candidate:
            x = replace(x, box_candidate=False)   # no box: the state machine does not see box candidates
        snap = self.machine.step(bar, x)
        fr = sr = 0
        if bar.valid:
            # V1R skips an invalid daily bar entirely (it does not enter EMA/ATR); the money flow skips it too and the colours carry over.
            self.last_cf = self.flow_fast.update(h, l, c, v)
            self.last_cs = self.flow_slow.update(h, l, c, v)
            nf, fr = line_color(c, x.fast, x.atr, x.fast_slope, self.last_cf, p.k_fast, self.cf.color,
                                p.slope_up, p.slope_down, p.flow_in, p.flow_out)
            ns, sr = line_color(c, x.slow, x.atr, x.slow_slope, self.last_cs, p.k_slow, self.cs.color,
                                p.slope_up, p.slope_down, p.flow_in, p.flow_out)
            self.cf.step(nf, fr)
            self.cs.step(ns, sr)
        return LineDay(date, o, h, l, c, v, bar.valid, bool(snap.ready), x.fast, x.slow, x.atr, x.er,
                       x.fast_slope, x.slow_slope, self.last_cf if bar.valid else None,
                       self.last_cs if bar.valid else None, self.cf.color, self.cs.color, fr, sr,
                       x.fast_color, x.slow_color, snap.regime, snap.prior_regime, snap.reason,
                       snap.up_votes, snap.down_votes, snap.trend_id, snap.trend_start, snap.trend_price,
                       snap.trend_atr, snap.box_active)


def run_line(bars, fast=12, slow=50, sid='X', params=V1_LINE):
    """bars: [(date, open, high, low, close, volume), ...] in ascending date order. Returns a list of LineDay."""
    line = StockLine(fast, slow, sid, params)
    return [line.update(*b) for b in bars]
