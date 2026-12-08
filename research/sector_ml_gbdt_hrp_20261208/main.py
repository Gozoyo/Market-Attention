from AlgorithmImports import *
from datetime import datetime
from bisect import bisect_left
import json, hashlib
import numpy as np
from policy import BudgetPolicy, rank_budget

class TenBpsFee(FeeModel):
    def get_order_fee(self, parameters):
        return OrderFee(CashAmount(abs(float(parameters.order.quantity))*float(parameters.security.price)*.001, 'USD'))

class MLIndustryChallengers(QCAlgorithm):
    def initialize(self):
        self.case = self.get_parameter('case', 'B')
        if self.case not in ('B','EW','G','H','IV'):
            raise ValueError('Unknown case')
        start=self.get_parameter('start','2010-01-01')
        end=self.get_parameter('end','2019-12-31')
        if start<'2010-01-01' or end>'2019-12-31':
            raise ValueError('Study date boundary violated')
        self.set_start_date(*map(int,start.split('-')))
        self.set_end_date(*map(int,end.split('-')))
        self.set_cash(10000000)
        self.set_time_zone(TimeZones.NEW_YORK)
        self.set_brokerage_model(BrokerageName.QUANTCONNECT_BROKERAGE, AccountType.MARGIN)
        self.settings.daily_precise_end_time = True
        self.settings.free_portfolio_value_percentage = .01
        self.key = self.get_parameter('input_key', '')
        if not self.key:
            raise ValueError('Frozen input key required')
        # Technical transport amendment: identical SHA-pinned input stays in QC.
        # Generated execution_input.py is cloud-only; contains no new data/model.
        from execution_input import load_frozen_input
        raw = load_frozen_input()
        self.input_sha = hashlib.sha256(raw.encode()).hexdigest()
        expected = self.get_parameter('input_sha', '')
        if self.input_sha != expected:
            raise ValueError('Input SHA mismatch')
        data = json.loads(raw)
        self.dates = data['dates']
        self.tickers = data['tickers']
        self.signal = data['signals']
        self.close = np.array(data['adjusted_close'], dtype=float)
        self.returns = np.full_like(self.close, np.nan)
        self.returns[1:] = self.close[1:]/self.close[:-1]-1
        self.column = {s:i for i,s in enumerate(self.tickers)}
        self.symbols = {}
        for ticker in self.tickers:
            sec=self.add_equity(ticker,Resolution.MINUTE,extended_market_hours=(ticker=='SPY'),
                                data_normalization_mode=DataNormalizationMode.RAW)
            sec.set_fee_model(TenBpsFee())
            sec.set_slippage_model(ConstantSlippageModel(0))
            # Broker capacity for simultaneous closing sell/buy orders;
            # desired economic asset exposure remains <=99% NAV.
            sec.set_leverage(2)
            self.symbols[ticker]=sec.symbol
        self.spy=self.symbols['SPY']
        self.set_benchmark(self.spy)
        self.policy=BudgetPolicy(events=False)
        self.scale=1.
        self.daily=[]; self.decisions=[]; self.fills=[]; self.actions=[]
        self.rejections=[]; self.seen_fills=set(); self.total_fees=0.; self.funding=0.
        self.last_record_date=None; self.last_funding_date=None; self.last_funding_cash=10000000.; self.last_nav=10000000.
        self.pending_reason='none'; self.fallback_days=0
        self.schedule.on(self.date_rules.every_day(self.spy),self.time_rules.before_market_close(self.spy,16),self.decide)
        # Extended-hours SPY clocks this event after regular ETF closes/MOC fills.
        self.schedule.on(self.date_rules.every_day(self.spy),self.time_rules.after_market_close(self.spy,1),self.record_close)

    def decide(self):
        today=str(self.time.date())
        idx=bisect_left(self.dates,today)-1
        if idx < 0:
            return
        day=self.dates[idx]
        if day<'2010-01-01' or day not in self.signal:
            return
        row=self.signal[day]
        if self.case in ('H','IV'):
            target=row['risk'][self.case]
            if set(target)!=set(row['momentum']) or abs(sum(target.values())-1)>1e-10 or max(target.values())>.25+1e-12:
                raise ValueError('Risk budget/universe failure')
        elif self.case=='G' and row.get('gbdt'):
            if row['gbdt_asof']>day or row['gbdt_label_end']>=row['gbdt_asof']:
                raise ValueError('Future GBDT model/label detected')
            if set(row['gbdt'])!=set(row['momentum']):
                raise ValueError('GBDT universe differs')
            target=rank_budget(row['gbdt'])
        elif self.case=='EW':
            target=rank_budget({k:0. for k in row['momentum']})
        elif self.case=='B' and row.get('en'):
            if row['model_asof']>day or row['train_label_end']>=row['model_asof']:
                raise ValueError('Future model/label detected')
            if set(row['en'])!=set(row['momentum']):
                raise ValueError('ML and baseline universe differ')
            target=rank_budget(row['en'])
        else:
            target=rank_budget(row['momentum'])
            if self.case in ('B','G'):
                self.fallback_days+=1
        change=self.policy.step(day,idx,target,execution_date=today)
        names=sorted(self.policy.book)
        columns=[self.column[k] for k in names]
        hist=self.returns[idx-20:idx+1,columns]
        if hist.shape[0]!=21 or not np.isfinite(hist).all():
            raise ValueError('Missing causal covariance history')
        w=np.array([self.policy.book[k] for k in names])
        sigma=float(np.std(hist@w,ddof=1)*np.sqrt(252))
        wanted=min(1.,.15/max(sigma,1e-10))
        adjust=change['changed'] or abs(wanted-self.scale)>.10
        if not adjust:
            return
        reason=change['reason'] if change['changed'] else 'volatility'
        self.scale=wanted
        targets={k:.99*self.scale*v for k,v in self.policy.book.items()}
        targets['BIL']=.99*(1-self.scale)
        nav=float(self.portfolio.total_portfolio_value)
        order_plan=[]
        for ticker,symbol in self.symbols.items():
            if ticker=='SPY':continue
            sec=self.securities[symbol]
            current=int(self.portfolio[symbol].quantity)
            weight=targets.get(ticker,0.)
            if weight>0 and (not sec.has_data or sec.price<=0):
                raise ValueError('Eligible ETF has no executable minute price: '+ticker)
            quantity=int(np.floor(nav*weight/float(sec.price))) if weight>0 else 0
            difference=quantity-current
            if difference:
                order_plan.append((difference,ticker,symbol,float(sec.price),quantity,current))
        self.pending_reason=reason
        submitted=[]
        # Sells submitted first. 1% account reserve; audit and charge any deficit.
        for quantity,ticker,symbol,minute_price,target_quantity,current_quantity in sorted(order_plan,key=lambda x:x[0]):
            ticket=self.market_on_close_order(symbol,quantity,tag=self.case+'|'+reason+'|'+day)
            submitted.append(dict(order_id=int(ticket.order_id),ticker=ticker,quantity=quantity,
                minute_price_used=minute_price,target_quantity=target_quantity,current_quantity=current_quantity))
        self.decisions.append(dict(date=today,signal_date=day,time=str(self.time),reason=reason,
            model_asof=row.get('gbdt_asof') if self.case=='G' else row.get('model_asof'),nav_at_submission=nav,scale=self.scale,estimated_sigma=sigma,
            sector_book=dict(self.policy.book),candidate=target,event_migration=change['migrated'] if reason=='event' else 0,
            month_event_used=self.policy.used,distance=change['distance'],targets=targets,orders=submitted))

    def on_order_event(self,event):
        if event.status in (OrderStatus.INVALID,OrderStatus.CANCELED):
            self.rejections.append(dict(time=str(self.time),id=int(event.order_id),status=str(event.status),message=str(event.message)))
        if event.fill_quantity==0:
            return
        uid=(int(event.order_id),int(event.id))
        if uid in self.seen_fills:
            raise ValueError('Duplicate fill event')
        self.seen_fills.add(uid)
        fee=float(event.order_fee.value.amount)
        self.total_fees+=fee
        order=self.transactions.get_order_by_id(event.order_id)
        self.fills.append(dict(date=str(self.time.date()),time=str(self.time),order_id=int(event.order_id),event_id=int(event.id),
            ticker=str(event.symbol.value),quantity=float(event.fill_quantity),price=float(event.fill_price),
            fee=fee,notional=abs(float(event.fill_quantity)*float(event.fill_price)),tag=str(order.tag)))

    def on_data(self,data):
        for kv in data.dividends:
            d=kv.value
            self.actions.append(dict(kind='dividend',date=str(self.time.date()),ticker=str(kv.key.value),distribution=float(d.distribution),quantity=float(self.portfolio[kv.key].quantity)))
        for kv in data.splits:
            d=kv.value
            self.actions.append(dict(kind='split',date=str(self.time.date()),ticker=str(kv.key.value),factor=float(d.split_factor),type=str(d.type)))

    def record_close(self):
        day=self.time.date()
        if self.last_record_date==day:
            return
        cash=float(self.portfolio.cash_book['USD'].amount)
        span=0 if self.last_funding_date is None else (day-self.last_funding_date).days
        charge=max(0.,-self.last_funding_cash)*.05*span/365
        if charge:
            self.portfolio.cash_book['USD'].add_amount(-charge)
            self.funding+=charge
        self.last_funding_date=day
        nav=float(self.portfolio.total_portfolio_value)
        holdings={t:dict(quantity=float(self.portfolio[s].quantity),price=float(self.securities[s].price),
                        value=float(self.portfolio[s].holdings_value))
                  for t,s in self.symbols.items() if self.portfolio[s].invested}
        stock=sum(v['value'] for t,v in holdings.items() if t not in ('SPY','BIL'))
        cash=float(self.portfolio.cash_book['USD'].amount)
        self.last_funding_cash=cash
        self.daily.append(dict(date=str(day),time=str(self.time),nav=nav,cash=cash,equity=stock,
            bil=holdings.get('BIL',{}).get('value',0.),holdings=holdings,fees=self.total_fees,
            funding=self.funding,scale=self.scale,accounting_error=nav-cash-sum(v['value'] for v in holdings.values())))
        self.last_record_date=day
        self.last_nav=nav
        self.plot('ML audit','NAV',nav)
        self.plot('ML audit','Cash',cash)
        self.plot('ML audit','Equity exposure',stock/nav)

    def on_end_of_algorithm(self):
        result=dict(case=self.case,input_sha=self.input_sha,initial_cash=10000000,
            daily=self.daily,decisions=self.decisions,fills=self.fills,corporate_actions=self.actions,
            rejected_orders=self.rejections,total_fees=self.total_fees,total_funding=self.funding,
            fallback_days=self.fallback_days,terminal_time=str(self.time),terminal_nav=float(self.portfolio.total_portfolio_value),
            transaction_fee_bps=10,slippage='zero separately; 10bps all-in execution-cost assumption',funding_rate=.05,
            financing='5% ACT/365 carried from prior observed close cash until next observation; intraday/intermediate corporate-action cash changes not measured',
            execution='previous-close signal; MOC submitted 16 minutes before regular close with minute prices',
            turnover='0.5 * sum absolute fill notional / prior-close NAV; includes BIL; initial deployment separately reported')
        key=self.get_parameter('output_key','')
        if not key or not self.object_store.save(key,json.dumps(result,separators=(',',':'),allow_nan=False)):
            raise ValueError('Result persistence failed')
        self.log('ML_RESULT '+json.dumps(dict(case=self.case,days=len(self.daily),fills=len(self.fills),
            rejects=len(self.rejections),fees=self.total_fees,funding=self.funding,key=key)))
