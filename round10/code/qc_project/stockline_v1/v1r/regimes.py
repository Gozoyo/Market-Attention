"""Features and causal state transitions; display colors never gate a state."""
from collections import deque
from copy import deepcopy
from .model import Config, Features, RegimeSnapshot


class EMA:
    def __init__(self, period):
        self.period=period
        self.seed=[]
        self.value=None

    def update(self, value):
        if self.value is None:
            self.seed.append(value)
            if len(self.seed)==self.period:
                self.value=sum(self.seed)/self.period
        else:
            self.value += 2/(self.period+1)*(value-self.value)
        return self.value


def independent_touches(values, condition, spacing=3):
    previous=-spacing
    count=0
    for i,value in enumerate(values):
        if i-previous>=spacing and condition(value):
            count+=1
            previous=i
    return count


class Indicators:
    def __init__(self, config=Config()):
        self.cfg=config
        self.fast=EMA(config.fast)
        self.slow=EMA(config.slow)
        self.bars=deque(maxlen=max(20,config.er_period))
        self.fast_values=deque(maxlen=6)
        self.slow_values=deque(maxlen=6)
        self.tr_seed=[]
        self.atr=None
        self.count=0
        self.last_date=None
        self.last=None

    def preview(self, bar):
        return deepcopy(self).update(bar)

    def update(self,b):
        if self.last_date is not None and b.date <= self.last_date:
            raise ValueError('Duplicate or out-of-order daily bar')
        self.last_date=b.date
        if not b.valid:
            # Never turn unavailable data into a range observation.
            return Features(b.date,b.sid,provisional=b.provisional,count=self.count)
        prior=list(self.bars)
        previous=prior[-1].close if prior else None
        tr=max(b.high-b.low,abs(b.high-previous),abs(b.low-previous)) if previous is not None else b.high-b.low
        if self.atr is None:
            self.tr_seed.append(tr)
            if len(self.tr_seed)==self.cfg.atr_period:
                self.atr=sum(self.tr_seed)/self.cfg.atr_period
        else:
            self.atr=((self.cfg.atr_period-1)*self.atr+tr)/self.cfg.atr_period
        f,s=self.fast.update(b.close),self.slow.update(b.close)
        self.fast_values.append(f)
        self.slow_values.append(s)
        self.count+=1
        er=change=None
        if len(prior)>=self.cfg.er_period:
            prices=[v.close for v in prior[-self.cfg.er_period:]]+[b.close]
            change=prices[-1]-prices[0]
            den=sum(abs(y-x) for x,y in zip(prices,prices[1:]))
            er=abs(change)/den if den else 0.
        ready=(self.count>=self.cfg.min_bars and self.atr is not None and self.atr>0
               and er is not None and len(self.fast_values)==6 and self.fast_values[0] is not None
               and len(self.slow_values)==6 and self.slow_values[0] is not None and len(prior)>=20)
        fc=self.last.fast_color if self.last else 'neutral'
        sc=self.last.slow_color if self.last else 'neutral'
        df=ds=gap=None
        cross='none'
        box=False
        lower=upper=None
        hi=max(v.close for v in prior[-10:]) if len(prior)>=10 else None
        lo=min(v.close for v in prior[-10:]) if len(prior)>=10 else None
        if f is not None and s is not None and self.atr and len(self.slow_values)==6 and self.slow_values[0] is not None:
            df=(f-self.fast_values[0])/self.atr
            ds=(s-self.slow_values[0])/self.atr
            gap=(f-s)/self.atr
            def color(value,old):
                return 'red' if value>self.cfg.color_threshold else 'green' if value<-self.cfg.color_threshold else old
            fc,sc=color(df,fc),color(ds,sc)
            if self.last and self.last.fast is not None and self.last.slow is not None:
                if f>s and self.last.fast<=self.last.slow:cross='up'
                elif f<s and self.last.fast>=self.last.slow:cross='down'
            if len(prior)>=20:
                window=prior[-20:]
                lower=min(v.low for v in window)
                upper=max(v.high for v in window)
                box=(upper-lower<=8*self.atr and abs(window[-1].close-window[0].close)<=2*self.atr
                     and abs(ds)<=.10 and lower<=b.close<=upper
                     and independent_touches(window,lambda v:v.high>=upper-.5*self.atr)>=2
                     and independent_touches(window,lambda v:v.low<=lower+.5*self.atr)>=2)
        result=Features(b.date,b.sid,ready,f,s,self.atr,er,change,df,ds,gap,fc,sc,cross,
                        hi,lo,box,lower,upper,self.count,b.provisional)
        self.bars.append(b)
        self.last=result
        return result


class RegimeMachine:
    def __init__(self,config=Config()):
        self.cfg=config
        self.regime='range'
        self.up_streak=self.down_streak=0
        self.below=self.above=0
        self.reverse_up=self.reverse_down=0
        self.box_streak=0
        self.lower=self.upper=None
        self.box_date=None
        self.break_up=self.break_down=0
        self.outside=0
        self.trend_id=0
        self.trend_start=self.trend_price=self.trend_atr=None
        self.last_date=None

    def preview(self,b,x):
        return deepcopy(self).step(b,x)

    def step(self,b,x):
        if self.last_date is not None and b.date<=self.last_date:
            raise ValueError('State evaluated more than once in a session')
        self.last_date=b.date
        old=self.regime
        if not b.valid or not x.ready:
            self.up_streak=self.down_streak=self.below=self.above=0
            self.reverse_up=self.reverse_down=self.box_streak=self.break_up=self.break_down=0
            return RegimeSnapshot(b.date,b.sid,None,old,'data_unavailable_or_warmup',False,
                                  trend_id=self.trend_id,provisional=b.provisional)
        a=x.atr
        uv=sum((x.gap>.10,x.slow_slope>.05,b.close>x.prior_high10+.25*a,
                x.er>=self.cfg.er_threshold and x.signed_change>0))
        dv=sum((x.gap<-.10,x.slow_slope<-.05,b.close<x.prior_low10-.25*a,
                x.er>=self.cfg.er_threshold and x.signed_change<0))
        up=x.fast>x.slow and b.close>x.slow and uv>=self.cfg.required_votes
        down=x.fast<x.slow and b.close<x.slow and dv>=self.cfg.required_votes
        self.up_streak=self.up_streak+1 if up else 0
        self.down_streak=self.down_streak+1 if down else 0
        uc=self.up_streak>=self.cfg.required_days
        dc=self.down_streak>=self.cfg.required_days
        self.below=self.below+1 if b.close<x.slow-.30*a else 0
        self.above=self.above+1 if b.close>x.slow+.30*a else 0
        self.reverse_down=self.reverse_down+1 if x.fast<x.slow and x.slow_slope<0 else 0
        self.reverse_up=self.reverse_up+1 if x.fast>x.slow and x.slow_slope>0 else 0
        self.box_streak=self.box_streak+1 if x.box_candidate else 0
        new_box=False
        if self.lower is None and self.box_streak>=3:
            self.lower,self.upper=x.candidate_lower,x.candidate_upper
            self.box_date=b.date
            new_box=True
            self.break_up=self.break_down=self.outside=0
        reason='no_confirmed_direction'
        if self.lower is not None:
            had_attempt=bool(self.break_up or self.break_down)
            self.break_up=self.break_up+1 if b.close>self.upper+.25*a else 0
            self.break_down=self.break_down+1 if b.close<self.lower-.25*a else 0
            self.outside=self.outside+1 if b.close>self.upper or b.close<self.lower else 0
            if self.break_up>=2 and uc:
                self.regime='up';reason='box_breakout_up_confirmed'
                self.lower=self.upper=None;self.box_date=None;self.box_streak=0
            elif self.break_down>=2 and dc:
                self.regime='down';reason='box_breakout_down_confirmed'
                self.lower=self.upper=None;self.box_date=None;self.box_streak=0
            else:
                self.regime='range'
                reason='box_confirmed' if new_box else 'box_breakout_failed' if had_attempt and self.lower<=b.close<=self.upper else 'box_pending_or_continuing'
                if self.outside>=5:
                    self.lower=self.upper=None;self.box_date=None;self.box_streak=0
                    reason='box_invalid_direction_unconfirmed'
        elif old=='up' and self.below<2 and self.reverse_down<5:
            self.regime='up';reason='up_continues'
        elif old=='down' and self.above<2 and self.reverse_up<5:
            self.regime='down';reason='down_continues'
        elif uc:
            self.regime='up';reason='up_confirmed'
        elif dc:
            self.regime='down';reason='down_confirmed'
        else:
            self.regime='range'
            if old=='up':reason='up_invalidated_no_down_confirmation'
            elif old=='down':reason='down_invalidated_no_up_confirmation'
        if self.regime in ('up','down') and self.regime!=old:
            self.trend_id+=1
            self.trend_start=b.date;self.trend_price=b.close;self.trend_atr=a
        if self.regime!=old:
            self.below=self.above=self.reverse_up=self.reverse_down=0
        return RegimeSnapshot(b.date,b.sid,self.regime,old,reason,True,uv,dv,self.trend_id,
                              self.trend_start,self.trend_price,self.trend_atr,
                              self.lower is not None,self.lower,self.upper,self.box_date,b.provisional)
