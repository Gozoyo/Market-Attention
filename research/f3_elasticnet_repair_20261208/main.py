from AlgorithmImports import *
from datetime import datetime
from bisect import bisect_left
import json, hashlib
import numpy as np

class TenBpsFee(FeeModel):
    def get_order_fee(self, parameters):
        return OrderFee(CashAmount(abs(float(parameters.order.quantity))*float(parameters.security.price)*.001, 'USD'))

class RepairedF3ElasticNet(QCAlgorithm):
    def initialize(self):
        self.case = self.get_parameter('case', 'EN')
        if self.case not in ('DV','EW','EN'):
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
        self.monthly=data['monthly']
        self.close=np.array(data['adjusted_close'],dtype=float)
        self.returns=np.full_like(self.close,np.nan)
        self.returns[1:]=self.close[1:]/self.close[:-1]-1
        self.column={sid:i for i,sid in enumerate(data['sids'])}
        self.symbols={};self.retired=set();self.book={};self.book_date=None
        for sid in data['sids']:
            symbol=Symbol(SecurityIdentifier.parse(sid),data['symbols'][sid])
            sec=self.add_security(symbol,Resolution.MINUTE,fill_forward=True,leverage=2,
                                  extended_market_hours=False,data_normalization_mode=DataNormalizationMode.RAW)
            if str(sec.symbol.id)!=sid:raise ValueError('Subscription SID changed '+sid)
            sec.set_fee_model(TenBpsFee());sec.set_slippage_model(ConstantSlippageModel(0))
            self.symbols[sid]=sec.symbol
        for ticker in ('BIL','SPY'):
            sec=self.add_equity(ticker,Resolution.MINUTE,extended_market_hours=(ticker=='SPY'),
                                data_normalization_mode=DataNormalizationMode.RAW)
            sec.set_fee_model(TenBpsFee());sec.set_slippage_model(ConstantSlippageModel(0));sec.set_leverage(2)
            self.symbols[ticker]=sec.symbol
        self.spy=self.symbols['SPY'];self.set_benchmark(self.spy)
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
        if day<'2010-01-01':return
        monthly=day in self.monthly
        if monthly:
            row=self.monthly[day]
            if self.case=='EN' and day>='2015-01-01':
                if row['model_asof']>day or row['train_label_end']>=row['model_asof']:
                    raise ValueError('Future supervised model')
            self.book={k:v for k,v in row['books'][self.case].items() if k not in self.retired}
            self.book_date=day
        if self.book_date is None:return
        row=self.monthly[self.book_date]
        names=sorted(self.book)
        hist=self.returns[idx-20:idx+1,[self.column[k] for k in names]]
        if hist.shape[0]!=21 or not np.isfinite(hist).all():
            raise ValueError('Missing causal stock covariance history '+day)
        w=np.array([self.book[k] for k in names])
        sigma=float(np.std(hist@w,ddof=1)*np.sqrt(252)) if names else 0.
        wanted=min(1.,.15/max(sigma,1e-10))
        forced=any(self.portfolio[self.symbols[k]].invested for k in self.retired)
        if not (monthly or abs(wanted-self.scale)>.10 or forced):return
        reason='monthly' if monthly else ('corporate_exit' if forced else 'volatility')
        self.scale=wanted
        targets={k:.99*self.scale*v for k,v in self.book.items()}
        targets['BIL']=.99-sum(targets.values())
        if min(targets.values())< -1e-12 or abs(sum(targets.values())-.99)>1e-10:
            raise ValueError('Invalid economic target')
        nav=float(self.portfolio.total_portfolio_value)
        order_plan=[];pending_orders=[]
        outstanding=list(self.transactions.get_open_order_tickets())
        for ticker,symbol in self.symbols.items():
            if ticker=='SPY':continue
            sec=self.securities[symbol]
            current=int(self.portfolio[symbol].quantity)
            weight=targets.get(ticker,0.)
            if weight>0 and (not sec.has_data or sec.price<=0):
                raise ValueError('Eligible stock has no executable minute price: '+ticker)
            quantity=int(np.floor(nav*weight/float(sec.price))) if weight>0 else 0
            pending=sum(int(t.quantity-t.quantity_filled) for t in outstanding if t.symbol==symbol)
            if current+pending<0:raise ValueError('Open orders would create short exposure '+ticker)
            if pending:pending_orders.append(dict(sid=str(symbol.id),remaining_quantity=pending))
            difference=quantity-current-pending
            if difference:
                order_plan.append((difference,ticker,symbol,float(sec.price),quantity,current))
        self.pending_reason=reason
        submitted=[]
        # Sells submitted first. 1% account reserve; audit and charge any deficit.
        for quantity,ticker,symbol,minute_price,target_quantity,current_quantity in sorted(order_plan,key=lambda x:x[0]):
            ticket=self.market_on_close_order(symbol,quantity,tag=self.case+'|'+reason+'|'+day)
            submitted.append(dict(order_id=int(ticket.order_id),ticker=ticker,quantity=quantity,
                minute_price_used=minute_price,target_quantity=target_quantity,current_quantity=current_quantity))
        self.decisions.append(dict(date=today,signal_date=day,book_signal_date=self.book_date,
            time=str(self.time),reason=reason,model_asof=row.get('model_asof'),
            nav_at_submission=nav,scale=self.scale,estimated_sigma=sigma,
            stock_book=dict(self.book),sector_budget=row['budgets'][self.case],
            targets=targets,orders=submitted,pending_orders=pending_orders))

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
            ticker=str(event.symbol.value),sid=str(event.symbol.id),quantity=float(event.fill_quantity),price=float(event.fill_price),
            fee=fee,notional=abs(float(event.fill_quantity)*float(event.fill_price)),tag=str(order.tag)))

    def on_data(self,data):
        for kv in data.dividends:
            d=kv.value
            self.actions.append(dict(kind='dividend',time=str(self.time),date=str(self.time.date()),ticker=str(kv.key.value),sid=str(kv.key.id),distribution=float(d.distribution),quantity=float(self.portfolio[kv.key].quantity)))
        for kv in data.splits:
            d=kv.value
            self.actions.append(dict(kind='split',time=str(self.time),date=str(self.time.date()),ticker=str(kv.key.value),sid=str(kv.key.id),factor=float(d.split_factor),type=str(d.type),reference_price=float(d.reference_price),post_split_security_price=float(self.securities[kv.key].price),post_split_quantity=float(self.portfolio[kv.key].quantity)))
        for kv in data.delistings:
            sid=str(kv.key.id)
            self.actions.append(dict(kind='delisting',date=str(self.time.date()),sid=sid,
                                     ticker=str(kv.key.value),type=str(kv.value.type)))
            self.retired.add(sid);self.book.pop(sid,None)
        for kv in data.symbol_changed_events:
            e=kv.value
            self.actions.append(dict(kind='mapping',date=str(self.time.date()),sid=str(kv.key.id),
                                     old=str(e.old_symbol),new=str(e.new_symbol)))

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
        holdings={t:dict(sid=str(s.id),ticker=str(s.value),quantity=float(self.portfolio[s].quantity),price=float(self.securities[s].price),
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
        self.plot('F3 audit','NAV',nav)
        self.plot('F3 audit','Cash',cash)
        self.plot('F3 audit','Equity exposure',stock/nav)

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
        self.log('F3_RESULT '+json.dumps(dict(case=self.case,days=len(self.daily),fills=len(self.fills),
            rejects=len(self.rejections),fees=self.total_fees,funding=self.funding,key=key)))
