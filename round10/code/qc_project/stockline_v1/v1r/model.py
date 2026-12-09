from dataclasses import dataclass, asdict
from math import isfinite
import hashlib
import json


@dataclass(frozen=True)
class Config:
    fast: int = 12
    slow: int = 50
    atr_period: int = 14
    er_period: int = 20
    er_threshold: float = .25
    confirmation: str = 'balanced'
    color_threshold: float = .10
    min_bars: int = 300
    initial_cash: float = 100000.
    cost_multiplier: float = 1.
    entry_mode: str = 'pullback'
    policy_version: str = 'v1r-approved-20260930'

    def __post_init__(self):
        if not (1 < self.fast < self.slow and self.atr_period > 1 and self.er_period > 1):
            raise ValueError('Invalid indicator periods')
        if self.confirmation not in ('fast', 'balanced', 'conservative'):
            raise ValueError('Invalid confirmation profile')
        if not (0 <= self.er_threshold <= 1 and self.initial_cash > 0 and self.cost_multiplier > 0):
            raise ValueError('Invalid parameters')
        if self.entry_mode not in ('pullback', 'cross', 'ordinary_ema', 'buy_hold'):
            raise ValueError('Invalid entry policy')

    @property
    def required_votes(self):
        return 3 if self.confirmation == 'conservative' else 2

    @property
    def required_days(self):
        return 1 if self.confirmation == 'fast' else 2

    @property
    def key(self):
        return f'ema{self.fast}-{self.slow}_atr{self.atr_period}_er{self.er_period}-{self.er_threshold:.2f}_{self.confirmation}'

    def digest(self):
        return hashlib.sha256(json.dumps(asdict(self),sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class Bar:
    date: str
    sid: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    factor: float = 1.
    tradable: bool = True
    provisional: bool = False
    signal_time: str = ''

    @property
    def valid(self):
        return (all(isfinite(x) for x in (self.open,self.high,self.low,self.close,self.volume,self.factor))
                and self.factor > 0 and self.low > 0 and self.volume >= 0
                and self.low <= min(self.open,self.close) <= max(self.open,self.close) <= self.high)

    @property
    def raw_close(self):
        return self.close / self.factor


@dataclass(frozen=True)
class Features:
    date: str
    sid: str
    ready: bool = False
    fast: float | None = None
    slow: float | None = None
    atr: float | None = None
    er: float | None = None
    signed_change: float | None = None
    fast_slope: float | None = None
    slow_slope: float | None = None
    gap: float | None = None
    fast_color: str = 'neutral'
    slow_color: str = 'neutral'
    cross: str = 'none'
    prior_high10: float | None = None
    prior_low10: float | None = None
    box_candidate: bool = False
    candidate_lower: float | None = None
    candidate_upper: float | None = None
    count: int = 0
    provisional: bool = False


@dataclass(frozen=True)
class RegimeSnapshot:
    date: str
    sid: str
    regime: str | None
    prior_regime: str | None
    reason: str
    ready: bool
    up_votes: int = 0
    down_votes: int = 0
    trend_id: int = 0
    trend_start: str | None = None
    trend_price: float | None = None
    trend_atr: float | None = None
    box_active: bool = False
    box_lower: float | None = None
    box_upper: float | None = None
    box_confirmed_date: str | None = None
    provisional: bool = False


def held_out(sid):
    return int(hashlib.sha256(sid.encode()).hexdigest()[:16],16) % 5 == 0
