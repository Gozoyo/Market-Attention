// Round 9 stage C, "addendum to amendment 5" of the protocol (2026-12-08): the same four groups (M1 = F3, M2 = eleven sectors by dollar volume, M3 = the sectors whose ETF is eligible at equal weight,
// M4 = the same sectors with rank weights from the model; before 2015 M4 uses a momentum rank) on 2010–2019 continuous (window T10) and on the two stress windows (covid, lday, each run on its own);
// trial runs M3ck, M4ck (window ck, the year 2010). Exploration, the main version is not changed.
// Injected after qc_page_c.js and qc_page_c9.js (submission, nodes, fill-price comparison and the monthly self-check all use the functions of the c9 file).
// Only the site's own endpoints are called: put files into R9 Sector, compile, submit backtests, read logs and order tables. No account is created, no backtest is deleted, no other project is touched.
// Nodes: counted before every submission; nothing is submitted if this account's running backtest nodes plus the one to submit exceed 3, or if limit of this session's own are still running.
(() => {
  const c9 = window.c9, Q = window.qc;
  const KEEP = ['pidA', 'pidC', 'pidR', 'pidF', 'pidD', 'cidC', 'cidC4', 'cidC5', 'cidC6', 'cidC7', 'cidR', 'cidF', 'cidD', 'runs', 'queue', 'limit', 'plan', 'hashes', 'auto_on', 'notes'];
  c9.save = function () { const keep = {}; for (const k of KEEP) if (this[k] !== undefined) keep[k] = this[k]; localStorage.setItem('r9cstate', JSON.stringify(keep)); };
  c9.notes = c9.notes || {};
  const FOUR = {M1: 'S3n15', M2: 'S2n15', M3: 'S2n15eq', M4: 'S2n15en'}, L4 = ['M1', 'M2', 'M3', 'M4'], WINS = ['T10', 'covid', 'lday'];
  c9.G6 = {ck: {M3ck: 'S2n15eq', M4ck: 'S2n15en'}, T10: FOUR, covid: FOUR, lday: FOUR};
  // Put the local files that were read in into R9 Sector (read back and compared after writing), then compile; the compile id is recorded as cidC7.
  c9.up6 = async function (names) { const out = []; for (const [file, as] of names) { if (this.files[file] === undefined) return {err: 'not read: ' + file}; out.push(await this.put(this.pidC, as, this.files[file])); } return out; };
  c9.build6 = async function () { const r = await this.compile(this.pidC); if (r.id) { this.cidC7 = r.id; this.save(); } return r; };
  // One backtest of the submission list. A label + window already submitted (and not voided) is not submitted again.
  c9.go6 = async function (label, win) {
    const sec = (this.G6[win] || {})[label]; if (!sec) return {err: 'not in the addendum list'};
    const had = this.runs.find(x => x.label === label && x.win === win && !x.void); if (had) return {id: had.id, dup: 1};
    if (!this.cidC7) return {err: 'no cidC7'};
    await this.status(); const nd = await this.nodes(), live = this.runs.filter(r => !r.done).length;
    if (nd.ours + 1 > 3 || nd.mine >= this.limit || live >= this.limit) return {held: {ours: nd.ours, mine: nd.mine, live}};
    const par = {run: this.RUN + '@' + win, ver: 'V2-0', fill: 'A', sw: 'none', act: 'L2', label, sec}, name = 'R9C ' + label + ' ' + win;
    const b = await Q('backtests/create', {projectId: this.pidC, compileId: this.cidC7, backtestName: name, parameters: par});
    if (!(b.success && b.backtest)) return {err: JSON.stringify(b.errors || b).slice(0, 200)};
    this.runs.push({label, win, name, params: par, id: b.backtest.backtestId, pid: this.pidC, cid: this.cidC7, d: new Date().toISOString(), a6: 1, nodes: nd}); this.save();
    return {id: b.backtest.backtestId, nodesBefore: nd};
  };
  c9.now6 = async function () {
    const nd = await this.nodes(); await this.status();
    return {t: new Date().toTimeString().slice(0, 8), nodes: nd, q: this.q6.length, last: this.last6, a6: this.runs.filter(r => r.a6).map(r => [r.label, r.win, r.id.slice(0, 8), r.status, r.progress, (r.err || '').slice(0, 120)]),
      otherLive: this.runs.filter(r => !r.done && !r.a6).map(r => [r.label, r.win])};
  };
  c9.q6 = c9.q6 || [];
  c9.pump6 = async function () { const out = []; while (this.q6.length) { const [l, w] = this.q6[0]; const res = await this.go6(l, w); if (res.id) { this.q6.shift(); out.push([l, w, res.id.slice(0, 8), res.dup ? 'dup' : 'new']); } else { out.push(['held', JSON.stringify(res).slice(0, 100)]); break; } } return out; };
  c9.auto6 = function (on) { if (this.timer6) clearInterval(this.timer6); this.timer6 = null; if (on) this.timer6 = setInterval(() => { if (!this.busy6) { this.busy6 = true; this.pump6().then(o => { this.last6 = o; this.busy6 = false; }, e => { this.last6 = {err: String(e)}; this.busy6 = false; }); } }, 40000); return on ? 'auto6 on' : 'auto6 off'; };
  // Record of this batch of backtests (read the same way as att5).
  c9.att6 = async function () {
    const out = [];
    for (const r of this.runs.filter(x => x.a6)) {
      const j = await Q('backtests/read', {projectId: r.pid, backtestId: r.id}); const b = j.backtest || j;
      const e = await Q('backtests/read/log', {projectId: r.pid, backtestId: r.id, start: 0, end: 100, query: 'LEAN Engine v'});
      const c = await Q('backtests/read/log', {projectId: r.pid, backtestId: r.id, start: 0, end: 100, query: 'completed in'});
      const m1 = ((e.logs || [])[0] || '').match(/LEAN Engine v([\d.]+)/), m2 = ((c.logs || []).slice(-1)[0] || '').match(/completed in ([\d.]+) seconds/);
      out.push({pid: r.pid, name: r.name, id: r.id, created: b.created, submitted: r.d, status: b.status, error: String(b.error || '').slice(0, 160), label: r.label, win: r.win, params: r.params, lean: m1 ? m1[1] : '', seconds: m2 ? Number(m2[1]) : null, void: r.void || false, cid: r.cid, nodesBefore: r.nodes || null});
    }
    return out;
  };
  // Overview of the monthly records of one backtest of Group 3 or 4: the number of eligible ETFs each month (first and last month of each stretch with the same count), how many momentum months and how many model months,
  // whether every month with a rebalance day before 2015 is recorded with mom = 1 and no fit date, whether every month from 2015 has a fit date and no mom, and months with no sector (event no_sector).
  c9.sum6 = async function (label, win) {
    const p = await this.getPay(label, win); if (p.err) return {err: p.err}; const ms = p.sector.months, seg = []; let mom = 0, fit = 0, bad = 0, cst = 0;
    for (const m of ms) { const ml = m.ml || {}, n = (ml.el || []).length; if (!seg.length || seg[seg.length - 1][0] !== n) seg.push([n, m.d, m.d, 1]); else { seg[seg.length - 1][2] = m.d; seg[seg.length - 1][3]++; }
      if (ml.kind === 'en') { if (ml.mom) mom++; if (ml.fit) fit++; if (ml.const) cst++; const early = m.d < '2015-01-01'; if (early !== (ml.mom === 1) || early === !!ml.fit) bad++; } }
    return {label, win, months: ms.length, first: ms[0] && [ms[0].d, ms[0].sig], seg, mom, fit, constM: cst, kindBad: bad, events: (p.events || []).filter(e => e.t === 'no_sector' || e.t === 'late_build').slice(0, 6), boot: p.boot && {built: p.boot.built, late: p.boot.late},
      fits: p.ml ? (p.ml.models || []).map(x => [x.asof, x.alpha, x.all_zero ? 0 : 1, x.train_rows, (x.folds || []).length]) : null, icErr: p.ml ? p.ml.err : null, icN: p.ml ? (p.ml.ic || []).filter(x => x[3] !== null).length : null,
      stats: ['cagr', 'sharpe', 'max_dd'].map(k => p.stats[k]), nav: p.nav, fails: [p.stats.rebuild_failures, p.stats.order_failures, p.stats.risk_data_gaps], secErrors: p.sector.errors};
  };
  // The 60 months of 2015–2019 in the continuous run (T10) against the standalone run of amendment 5 (IS), month by month: in how many months eligible ETFs, scores, weights, sector shares, slots and holdings differ;
  // and whether the 20 fits have the same training rows, the same alpha and the same coefficients.
  c9.cmpIS6 = async function (label) {
    const J = JSON.stringify, a = await this.getPay(label, 'T10'), b = await this.getPay(label, 'IS'); if (a.err || b.err) return {err: a.err || b.err};
    const ma = a.sector.months.filter(m => m.d >= '2015-01-01'), mb = b.sector.months, o = {months: [ma.length, mb.length], dDiff: 0, elDiff: 0, scDiff: 0, scMax: 0, wDiff: 0, pDiff: 0, kDiff: 0, bookDiff: 0};
    ma.forEach((m, i) => { const q = mb[i]; if (!q || q.d !== m.d) { o.dDiff++; return; } const x = m.ml || {}, y = q.ml || {};
      if (J(x.el) !== J(y.el)) o.elDiff++; if (J(x.sc) !== J(y.sc)) { o.scDiff++; (x.sc || []).forEach((v, k) => { const d = Math.abs(v - ((y.sc || [])[k] || 0)); if (d > o.scMax) o.scMax = d; }); }
      if (J(x.w) !== J(y.w)) o.wDiff++; if (J(m.p) !== J(q.p)) o.pDiff++; if (J(m.k) !== J(q.k)) o.kDiff++; if (J(m.hold.map(h => h.slice(0, 3))) !== J(q.hold.map(h => h.slice(0, 3)))) o.bookDiff++; });
    if (a.ml && b.ml) { const A = a.ml.models || [], B = b.ml.models || []; o.fits = [A.length, B.length];
      o.fitsSame = A.length === B.length && A.every((x, i) => x.asof === B[i].asof && x.rows_sha256 === B[i].rows_sha256 && x.alpha === B[i].alpha && J(x.coef) === J(B[i].coef) && x.intercept === B[i].intercept);
      o.fitRowsSame = A.filter((x, i) => B[i] && x.rows_sha256 === B[i].rows_sha256).length; o.fitCoefSame = A.filter((x, i) => B[i] && J(x.coef) === J(B[i].coef) && x.alpha === B[i].alpha).length; }
    return o;
  };
  // Fill check of one window: read all orders of the four backtests and of the 12-05 backtests of the same rules (with security ids, resumable, at most maxMs milliseconds per call); compare fill prices order by order for the six pairs;
  // count the cases where one ticker at one time maps to two security ids; orders in sector ETFs in the order tables of Groups 3 and 4; compare M1 (and for T10 also M2) with the 12-05 backtest of the same rules order by order.
  // Results are recorded in notes.a6chk. Returns pending when not finished; call again to continue.
  c9.chkWin6 = async function (win, maxMs) {
    const t0 = Date.now(), OLDL = {T10: {M1: 'S3n15g', M2: 'S2n15g'}, covid: {M1: 'F3w'}, lday: {M1: 'F3w'}}[win], todo = L4.concat(Object.values(OLDL));
    for (const l of todo) { const left = (maxMs || 22000) - (Date.now() - t0); if (left < 1500) return {pending: l}; const r = await this.ordersId(l, win, left); if (r.err) return r; if (!r.done) return {pending: l, read: r.read, n: r.n}; }
    const N = this.notes.a6chk = this.notes.a6chk || {px: {}, clash: {}, etfOrders: {}, oldpx: [], orders: {}};
    N.px[win] = []; for (let i = 0; i < 4; i++) for (let j = i + 1; j < 4; j++) { const p = this.pxPairId(L4[i], win, L4[j], win); N.px[win].push({a: p.a, b: p.b, common: p.common, different: p.different, first: p.first}); }
    N.clash[win] = {}; N.orders[win] = {}; for (const l of L4) { N.clash[win][l] = this.tickerClash(l, win); N.orders[win][l] = this._oid[win + '|' + l].rows.length; }
    N.etfOrders[win] = {M3: this.etfOrders('M3', win), M4: this.etfOrders('M4', win)};
    N.oldpx = N.oldpx.filter(p => p.a.split('@')[1] !== win);
    for (const [l, o] of Object.entries(OLDL)) { const p = this.pxPairId(l, win, o, win); N.oldpx.push({a: p.a, b: p.b, orders: p.orders, common: p.common, different: p.different, first: p.first}); }
    this.save();
    return {win, px: N.px[win].map(p => [p.common, p.different]), clash: Object.values(N.clash[win]).map(c => c.clash), etf: N.etfOrders[win], orders: N.orders[win], oldpx: N.oldpx.filter(p => p.a.split('@')[1] === win).map(p => [p.b, p.orders, p.common, p.different])};
  };
  // The compact bundle brought back (v = 9). It carries only what is not already held locally:
  //   in every window M1 is compared item by item with the 12-05 backtest of the same rules (T10: S3n15g; covid, lday: F3w); if dates, r, rf, spy, gross and the monthly records are all the same, only statistics are carried (all data of that run are already held locally);
  //   when the monthly records of M2@T10 equal those of S2n15g@T10 of 12-05, holdings are not carried (held locally), but daily returns are (the local copy keeps only 5 decimals);
  //   everything else carries daily returns (× 1e8 rounded; the payload has 8 decimals anyway), daily stock exposure (× 1e4, stored as day-to-day differences), monthly sector shares (× 1e6), slots and target holdings (ticker, sector, weight × 1e6);
  //   monthly model records of Groups 3 and 4: the list of eligible ETFs coded as an index (els); M4 carries the scores (× 1e6 rounded; one number in months where they are all the same), "rank − 1" (= weight × n (n − 1) ÷ 2), and whether the month is a momentum month;
  //   if the 20 fits of M4@T10 are exactly those of M4@IS of amendment 5 (cmpIS6), only "same" is recorded and they are not carried again.
  // The monthly list fingerprints are compared here (aligned on rebalance days) and the number of differing months is brought back. Also carried: the list of this batch's backtests (att6) and the checks made on the page (notes.a6chk, a6trial). No prices.
  c9.bundle7 = async function (tag) {
    const J = JSON.stringify, OLD = {T10: {M1: 'S3n15g', M2: 'S2n15g'}, covid: {M1: 'F3w'}, lday: {M1: 'F3w'}};
    const ST = ['cagr', 'vol', 'sharpe', 'max_dd', 'avg_exposure', 'annual_traded_x_nav', 'annual_one_way_turnover', 'fees', 'days', 'rebuilds', 'rebuild_failures', 'risk_data_gaps', 'order_failures', 'spy', 'avg_names_daily', 'avg_names_monthly', 'avg_target_turnover', 'longest_underwater_months', 'daily_vol', 'worst_day'];
    const els = [], elIdx = el => { const s = el.join(' '); let i = els.indexOf(s); if (i < 0) { els.push(s); i = els.length - 1; } return i; };
    const model = x => ({asof: x.asof, alpha: x.alpha, cv_mse: x.cv_mse, folds: (x.folds || []).length, validation_rows: x.validation_rows, train_rows: x.train_rows, train_dates: x.train_dates, train_first: x.train_first, train_last: x.train_last, label_end: x.label_end, coef: x.coef, intercept: x.intercept, all_zero: x.all_zero, iterations: x.iterations, rows_sha: String(x.rows_sha256).slice(0, 16), libraries: x.libraries});
    const out = {v: 9, t: new Date().toISOString(), els, wins: {}, cmpIS: {M3: await this.cmpIS6('M3'), M4: await this.cmpIS6('M4')}};
    for (const win of WINS) {
      const P = {}; for (const l of L4) { P[l] = await this.getPay(l, win); if (P[l].err) return {err: l + '@' + win + ': ' + P[l].err}; }
      for (const l of L4.slice(1)) for (const k of ['dates', 'rf', 'spy']) if (J(P[l][k]) !== J(P.M1[k])) return {err: l + '@' + win + ' ' + k + ' differs from M1'};
      const W = out.wins[win] = {n: P.M1.r.length, first: P.M1.dates[0], last: P.M1.dates[P.M1.dates.length - 1], old: {}, runs: {}};
      const fp = {}; for (const l of L4) { fp[l] = {}; for (const m of P[l].sector.months) fp[l][m.d] = await this.fpm(m); }
      W.fpMonths = Object.keys(fp.M1).length; W.fpDiff = 0; W.fpMissing = 0;
      for (const d of Object.keys(fp.M1)) { const s = new Set(); for (const l of L4) { if (fp[l][d] === undefined) W.fpMissing++; else s.add(fp[l][d]); } if (s.size !== 1) W.fpDiff++; }
      const same = {};
      for (const [l, o] of Object.entries(OLD[win])) {
        const F = await this.getPay(o, win); if (F.err) { W.old[l] = {label: o, err: F.err}; continue; }
        const s = {}; for (const k of ['dates', 'r', 'rf', 'spy', 'gross']) s[k] = J(P[l][k]) === J(F[k]); s.months = J(P[l].sector.months) === J(F.sector.months);
        let dr = 0, mx = 0; const n = Math.min(P[l].r.length, F.r.length); for (let i = 0; i < n; i++) { const d = Math.abs(P[l].r[i] - F.r[i]); if (d > 0) dr++; if (d > mx) mx = d; }
        W.old[l] = {label: o, id: this.run(o, win).id, sha: F._sha, same: s, days: [P[l].r.length, F.r.length], rDifferent: dr, rMaxAbs: mx, nav: [P[l].nav, F.nav]}; same[l] = Object.values(s).every(v => v);
      }
      if (!same.M1) W.shared = {dates: P.M1.dates, rf: P.M1.rf, spy: P.M1.spy};
      for (const l of L4) {
        const p = P[l], r = this.run(l, win), stats = {}; for (const k of ST) stats[k] = p.stats[k];
        const o = W.runs[l] = {id: r.id, sha: p._sha, saved: p._saved, run: p.run, sec: p.sector.ver, secErrors: p.sector.errors, nav: p.nav, traded: p.traded, boot: {built: p.boot.built, late: p.boot.late},
          events: (p.events || []).filter(e => e.t === 'no_sector' || e.t === 'late_build'), months: p.sector.months.length, stats};
        // Cumulative totals at 10:00 on the first rebalance day of each year (fees, stock traded value, traded value including BIL), used to split turnover and fees by year and by stretch; the last row is the total at the end.
        if (p.sq && p.sq.rows) { const seen = {}; o.sqY = []; for (const x of p.sq.rows) { const y = x[0].slice(0, 4); if (!seen[y]) { seen[y] = 1; o.sqY.push([x[0], x[5], x[6], x[7]]); } } o.sqY.push(['end'].concat(p.sq.end)); }
        if (l === 'M1' && same.M1) continue;
        const R = p.r.map(x => Math.round(x * 1e8)), G = p.gross.map(x => Math.round(x * 1e4));
        if (R.some((x, i) => Math.abs(x / 1e8 - p.r[i]) > 1e-12)) return {err: l + '@' + win + ' r is not 8 decimals'};
        o.r = R; o.gd = G.map((x, i) => i ? x - G[i - 1] : x); o.ms = [];
        const noHold = l === 'M2' && same.M2;
        for (const m of p.sector.months) {
          const x = {d: m.d, sig: m.sig, left: m.left, p: Object.fromEntries(Object.entries(m.p).map(([s, v]) => [s, Math.round(v * 1e6)])), k: m.k};
          if (!noHold) x.hold = m.hold.map(h => h.slice(0, 3));
          if (m.ml) { const n = m.ml.el.length; x.ml = {e: elIdx(m.ml.el)};
            if (m.ml.kind === 'en') { x.ml.c = m.ml.const; if (m.ml.mom) x.ml.m = 1; else x.ml.fit = m.ml.fit;
              if (m.ml.const) x.ml.s = Math.round(m.ml.sc[0] * 1e6); else { x.ml.s = m.ml.sc.map(v => Math.round(v * 1e6)); x.ml.q = m.ml.w.map(w => Math.round(w * n * (n - 1)) / 2); } } }
          o.ms.push(x);
        }
        if (noHold) o.monthsSameAs = OLD[win][l];
        if (p.ml) { const fitsSame = win === 'T10' && l === 'M4' && out.cmpIS.M4.fitsSame; o.ml = {kind: p.ml.kind, err: p.ml.err, ic: p.ml.ic, models: fitsSame ? 'same as M4@IS' : (p.ml.models || []).map(model)}; }
      }
    }
    out.meta = {att: await this.att6(), chk: this.notes.a6chk, trial: this.notes.a6trial};
    return this.pack(out, tag);
  };
  c9.save();
  return 'c9 a6 ready: runs ' + c9.runs.length + ', a6 ' + c9.runs.filter(r => r.a6).length + ', limit ' + c9.limit + ', pidC ' + c9.pidC + ', cidC6 ' + String(c9.cidC6).slice(0, 12) + ', cidC7 ' + String(c9.cidC7).slice(0, 12);
})()
