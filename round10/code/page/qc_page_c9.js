// Round 9 stage C, protocol amendment 5 (2026-12-08): how the sector money is split, four groups side by side (M1 = F3, M2 = eleven sectors by dollar volume, M3 = the sectors whose ETF is eligible at equal weight,
// M4 = the same sectors with Elastic Net rank weights), window IS, each run on its own; trial runs M3ck, M4ck (window ckm). Exploration, the main version is not changed.
// Needs only qc_page_c.js injected before it (the scripts in between are not used; the two functions used to compare fill prices by security id are copied unchanged from qc_page_c8.js).
// Only the site's own endpoints are called: put files into R9 Sector, compile, submit backtests, read logs and order tables. No account is created, no backtest is deleted, no other project is touched.
// Nodes: counted before every submission; nothing is submitted if this account's running backtest nodes plus the one to submit exceed 3, or if limit of this session's own are still running.
(() => {
  const c9 = window.c9, Q = window.qc;
  const KEEP = ['pidA', 'pidC', 'pidR', 'pidF', 'pidD', 'cidC', 'cidC4', 'cidC5', 'cidC6', 'cidR', 'cidF', 'cidD', 'runs', 'queue', 'limit', 'plan', 'hashes', 'auto_on', 'notes'];
  c9.save = function () { const keep = {}; for (const k of KEEP) if (this[k] !== undefined) keep[k] = this[k]; localStorage.setItem('r9cstate', JSON.stringify(keep)); };
  c9.notes = c9.notes || {};
  c9.G5 = {ckm: {M3ck: 'S2n15eq', M4ck: 'S2n15en'}, IS: {M1: 'S3n15', M2: 'S2n15', M3: 'S2n15eq', M4: 'S2n15en'}};
  // The backtest nodes of this organisation are shared (10 seen on 12-08). "Ours" = running nodes whose user is this account (recognised the same way as in the earlier scripts); nodes taken by others are not counted but are listed.
  c9.nodes = async function () {
    const nd = await Q('projects/nodes/read', {projectId: this.pidC}); const bt = (nd.nodes && nd.nodes.backtest) || [], busy = bt.filter(n => n.busy);
    const ours = busy.filter(n => /^ACCOUNT_NAME/.test(n.usedBy || '')), mineP = [this.pidC, this.pidR, this.pidF, this.pidD].filter(Boolean);
    return {all: bt.length, busy: busy.length, ours: ours.length, oursProjects: ours.map(n => Number(n.projectId)), mine: ours.filter(n => mineP.includes(Number(n.projectId))).length};
  };
  // One backtest of the submission list. A label + window already submitted (and not voided) is not submitted again.
  c9.go5 = async function (label, win) {
    const sec = (this.G5[win] || {})[label]; if (!sec) return {err: 'not in the amendment 5 list'};
    const had = this.runs.find(x => x.label === label && x.win === win && !x.void); if (had) return {id: had.id, dup: 1};
    if (!this.cidC6) return {err: 'no cidC6'};
    await this.status(); const nd = await this.nodes(), live = this.runs.filter(r => !r.done).length;
    if (nd.ours + 1 > 3 || nd.mine >= this.limit || live >= this.limit) return {held: {ours: nd.ours, mine: nd.mine, live}};
    const par = {run: this.RUN + '@' + win, ver: 'V2-0', fill: 'A', sw: 'none', act: 'L2', label, sec}, name = 'R9C ' + label + ' ' + win;
    const b = await Q('backtests/create', {projectId: this.pidC, compileId: this.cidC6, backtestName: name, parameters: par});
    if (!(b.success && b.backtest)) return {err: JSON.stringify(b.errors || b).slice(0, 200)};
    this.runs.push({label, win, name, params: par, id: b.backtest.backtestId, pid: this.pidC, cid: this.cidC6, d: new Date().toISOString(), a5: 1, nodes: nd}); this.save();
    return {id: b.backtest.backtestId, nodesBefore: nd};
  };
  c9.now5 = async function () {
    const nd = await this.nodes(); await this.status();
    return {t: new Date().toTimeString().slice(0, 8), nodes: nd, a5: this.runs.filter(r => r.a5).map(r => [r.label, r.win, r.id.slice(0, 8), r.status, r.progress, (r.err || '').slice(0, 160)]),
      otherLive: this.runs.filter(r => !r.done && !r.a5).map(r => [r.label, r.win])};
  };
  // A failed backtest: read out the error message and the last lines of the log.
  c9.err5 = async function (label, win) {
    const r = this.run(label, win); if (!r) return {err: 'no run'};
    const j = await Q('backtests/read', {projectId: r.pid, backtestId: r.id}); const b = j.backtest || j;
    const lg = await Q('backtests/read/log', {projectId: r.pid, backtestId: r.id, start: 0, end: 100, query: 'rror'});
    return {status: b.status, error: String(b.error || '').slice(0, 900), stack: String(b.stacktrace || '').slice(0, 1500), logs: (lg.logs || []).slice(-6).map(x => String(x).slice(0, 300))};
  };
  // Monthly fingerprint at "list level": only the size of the list, the number eligible, and each sector's share of dollar volume and number of names; it does not depend on the version. On one set of platform data the four groups must agree.
  c9.fpm = async function (m) { return (await this.sha(JSON.stringify([m.d, m.sig, m.nm, m.ne, m.nr, m.nl, m.n0, m.w0, m.wt, m.dv0, m.dvs, m.spw, m.cnt]))).slice(0, 12); };
  // The small bundle brought back (v = 7): for every backtest the statistics, daily returns and stock exposure, monthly target holdings (ticker, sector, weight), sector shares and slots, model records.
  // No prices. The full result payload stays in the platform's Object Store (R9_C/<label>_<window>.json.gz); its hash is recorded here.
  c9.slim5 = async function (label, win) {
    const p = await this.getPay(label, win); if (p.err) return {err: p.err}; const r = this.run(label, win), months = [];
    for (const m of ((p.sector || {}).months || [])) months.push({d: m.d, sig: m.sig, nm: m.nm, ne: m.ne, nr: m.nr, nl: m.nl, n0: m.n0, fp: await this.fpm(m), src: m.src, p: m.p, k: m.k, pool: m.pool, left: m.left, hold: m.hold.map(h => h.slice(0, 5)), ml: m.ml || null});
    const ml = p.ml ? {kind: p.ml.kind, err: p.ml.err, ic: p.ml.ic, models: (p.ml.models || []).map(x => ({asof: x.asof, alpha: x.alpha, cv_mse: x.cv_mse, folds: (x.folds || []).length, validation_rows: x.validation_rows, train_rows: x.train_rows, train_dates: x.train_dates, train_first: x.train_first, train_last: x.train_last, label_end: x.label_end, rows_by_ticker: x.rows_by_ticker, coef: x.coef, intercept: x.intercept, all_zero: x.all_zero, iterations: x.iterations, dual_gap: x.dual_gap, rows_sha: String(x.rows_sha256).slice(0, 16), libraries: x.libraries}))} : null;
    return {label, win, id: r.id, sha: p._sha, saved: p._saved, run: p.run, start: p.start, end: p.end, sec: (p.sector || {}).ver, secErrors: (p.sector || {}).errors, stats: p.stats, nav: p.nav, traded: p.traded, boot: p.boot, events: (p.events || []).length,
      dates: p.dates, r: p.r, rf: p.rf, spy: p.spy, gross: p.gross.map(x => Math.round(x * 1e4) / 1e4), months, ml};
  };
  c9.bundle5 = async function (items, tag) {
    const out = {v: 7, t: new Date().toISOString(), runs: {}, shared: null, sameDates: true};
    for (const [label, win] of items) {
      const s = await this.slim5(label, win); if (s.err) return {err: label + '@' + win + ': ' + s.err};
      const key = win; out.shared = out.shared || {};
      if (!out.shared[key]) out.shared[key] = {dates: s.dates, rf: s.rf, spy: s.spy};
      else if (JSON.stringify([s.dates, s.rf, s.spy]) !== JSON.stringify([out.shared[key].dates, out.shared[key].rf, out.shared[key].spy])) out.sameDates = false;
      delete s.dates; delete s.rf; delete s.spy; out.runs[label + '@' + win] = s;
    }
    return this.pack(out, tag);
  };
  // Record of this batch of backtests: id, name, submission time, status, LEAN version, run time (read from each one's log).
  c9.att5 = async function () {
    const out = [];
    for (const r of this.runs.filter(x => x.a5)) {
      const j = await Q('backtests/read', {projectId: r.pid, backtestId: r.id}); const b = j.backtest || j;
      const e = await Q('backtests/read/log', {projectId: r.pid, backtestId: r.id, start: 0, end: 100, query: 'LEAN Engine v'});
      const c = await Q('backtests/read/log', {projectId: r.pid, backtestId: r.id, start: 0, end: 100, query: 'completed in'});
      const m1 = ((e.logs || [])[0] || '').match(/LEAN Engine v([\d.]+)/), m2 = ((c.logs || []).slice(-1)[0] || '').match(/completed in ([\d.]+) seconds/);
      out.push({pid: r.pid, name: r.name, id: r.id, created: b.created, submitted: r.d, status: b.status, error: String(b.error || '').slice(0, 160), label: r.label, win: r.win, params: r.params, lean: m1 ? m1[1] : '', seconds: m2 ? Number(m2[1]) : null, void: r.void || false, cid: r.cid, nodesBefore: r.nodes || null});
    }
    return out;
  };
  // Two result payloads compared item by item: daily returns, monthly target holdings (ticker, sector, weight), monthly list fingerprints.
  c9.same5 = async function (a, winA, b, winB) {
    const x = await this.getPay(a, winA), y = await this.getPay(b, winB); if (x.err || y.err) return {err: x.err || y.err};
    const n = Math.min(x.r.length, y.r.length); let dr = 0, mx = 0; const firstR = [];
    for (let i = 0; i < n; i++) { const d = Math.abs(x.r[i] - y.r[i]); if (d > 0) { dr++; if (firstR.length < 3) firstR.push([x.dates[i], x.r[i], y.r[i]]); } if (d > mx) mx = d; }
    const ma = (x.sector || {}).months || [], mb = (y.sector || {}).months || []; let book = 0, fp = 0; const firstB = [];
    const s = m => m && m.d + JSON.stringify(m.hold.map(h => h.slice(0, 3)));
    for (let i = 0; i < Math.max(ma.length, mb.length); i++) { if (s(ma[i]) !== s(mb[i])) { book++; if (firstB.length < 3) firstB.push([(ma[i] || {}).d, (mb[i] || {}).d]); } if (ma[i] && mb[i] && (await this.fpm(ma[i])) !== (await this.fpm(mb[i]))) fp++; }
    return {a: a + '@' + winA, b: b + '@' + winB, days: [x.r.length, y.r.length], sameDates: x.dates.join() === y.dates.join(), rDifferent: dr, rMaxAbs: mx, firstR, months: [ma.length, mb.length], bookDifferent: book, firstB, fpDifferent: fp,
      nav: [x.nav, y.nav], stats: ['cagr', 'sharpe', 'max_dd', 'fees'].map(k => [k, x.stats[k], y.stats[k]])};
  };
  // The next three are copied unchanged from qc_page_c8.js: read all orders of a backtest (with security ids, resumable); compare the fill prices of two backtests order by order on "security id | order time | order type";
  // and count, within one backtest, the cases where one "ticker | time | type" maps to more than one security id.
  c9._oid = c9._oid || {};
  c9.ordersId = async function (label, win, maxMs) {
    const key = win + '|' + label, r = this.run(label, win); if (!r) return {err: 'no run ' + key};
    const o = this._oid[key] = this._oid[key] || {n: null, rows: [], next: 0, done: false}; const t0 = Date.now(); let fails = 0;
    while (!o.done && Date.now() - t0 < (maxMs || 25000)) {
      let j; try { j = await Q('backtests/orders/read', {projectId: r.pid, backtestId: r.id, start: o.next, end: o.next + 100}); }
      catch (e) { fails++; if (fails > 6) return {key, err: String(e).slice(0, 80), read: o.rows.length}; await new Promise(z => setTimeout(z, 1500)); continue; }
      const got = j.orders || [];
      if (!got.length) { if (o.n !== null && o.next >= o.n) { o.done = true; break; } if (j.length === 0) { o.n = 0; o.done = true; break; } await new Promise(z => setTimeout(z, 2000)); continue; }
      if (j.length) o.n = j.length;
      for (const x of got) o.rows.push([x.symbol && x.symbol.id, x.symbol && x.symbol.value, x.time, x.type, x.price, x.quantity, x.status]);
      o.next += 100; if (o.n !== null && o.rows.length >= o.n) o.done = true;
    }
    return {key, n: o.n, read: o.rows.length, done: o.done, fails};
  };
  c9.pxPairId = function (a, winA, b, winB) {
    const R = (l, w) => (this._oid[w + '|' + l] || {rows: []}).rows, keyId = x => x[0] + '|' + x[2] + '|' + x[3];
    const m = {}; for (const x of R(b, winB)) if (x[4] > 0) m[keyId(x)] = x[4];
    let common = 0, diff = 0; const first = [];
    for (const x of R(a, winA)) { if (!(x[4] > 0)) continue; const k = keyId(x); if (!(k in m)) continue; common++; if (m[k] !== x[4]) { diff++; if (first.length < 3) first.push([k, x[4], m[k]]); } }
    return {a: a + '@' + winA, b: b + '@' + winB, orders: [R(a, winA).length, R(b, winB).length], common, different: diff, first};
  };
  c9.tickerClash = function (label, win) {
    const m = {}; let clash = 0; const ex = [];
    for (const x of (this._oid[win + '|' + label] || {rows: []}).rows) { const k = x[1] + '|' + x[2] + '|' + x[3]; if (m[k] && m[k] !== x[0]) { clash++; if (ex.length < 3) ex.push([k, m[k], x[0]]); } m[k] = x[0]; }
    return {clash, ex};
  };
  // Whether the order table has any order in a sector ETF (these two versions subscribe to the ETFs for history only; there should be no fills).
  c9.etfOrders = function (label, win) {
    const etf = ['XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY', 'XLRE', 'XLC'];
    return (this._oid[win + '|' + label] || {rows: []}).rows.filter(x => etf.includes(x[1])).length;
  };
  // The next three blocks were first typed directly on the page after the trial runs of 12-08, and were added to this file unchanged once the checks were done, for the record.
  // Self-check of the monthly records (protocol amendment 5, section 5, item 2): the sector weights can be recomputed from the recorded predictions with the rank formula (1 ÷ n for the equal-weight version);
  // the sectors in the month's sector shares = the sectors with a weight above 0 (a missing one is recorded as dropped); slots add up to 15, at least 1 name per sector, and they match the number of holdings;
  // holdings add up to the sector share sector by sector (in months with no cash kept back); holdings plus the part kept as cash add up to 100%; no stock above 20%.
  const CODE5 = {XLB: 101, XLY: 102, XLF: 103, XLRE: 104, XLP: 205, XLV: 206, XLU: 207, XLC: 308, XLE: 309, XLI: 310, XLK: 311};
  c9.chk5 = async function (label, win) { const p = await this.getPay(label, win); if (p.err) return {err: p.err}; const bad = []; let months = 0, constM = 0; const nEl = {};
    for (const m of p.sector.months) { months++; const ml = m.ml; if (!ml) { bad.push([m.d, 'noml']); continue; } const n = ml.el.length; nEl[n] = (nEl[n] || 0) + 1; let w;
      if (ml.kind === 'eq') w = ml.el.map(_ => 1 / n); else { const sc = ml.sc; const rank = sc.map(v => { let less = 0, eq = 0; for (const u of sc) { if (u < v) less++; else if (u === v) eq++; } return less + (eq + 1) / 2; }); w = rank.map(r => 2 * (r - 1) / (n * (n - 1))); const allSame = sc.every(v => v === sc[0]); if (allSame) constM++; if ((ml.const === 1) !== allSame) bad.push([m.d, 'constflag']); }
      if (w.some((v, i) => Math.abs(v - ml.w[i]) > 1e-12)) bad.push([m.d, 'w']);
      const pos = {}; ml.el.forEach((t, i) => { if (ml.w[i] > 0) pos[CODE5[t]] = ml.w[i]; }); const inP = Object.keys(m.p); const tot = inP.reduce((a, s) => a + (pos[s] || 0), 0);
      for (const s of inP) if (!(pos[s] > 0) || Math.abs(m.p[s] - pos[s] / tot) > 1e-6) bad.push([m.d, 'p', s]);
      if (inP.length !== Object.keys(pos).length) bad.push([m.d, 'dropped', Object.keys(pos).filter(s => !inP.includes(s)).join('+')]);
      const ks = Object.values(m.k); if (ks.reduce((a, b) => a + b, 0) !== 15 || Math.min(...ks) < 1 || Object.keys(m.k).join() !== inP.join()) bad.push([m.d, 'k']);
      const hs = {}, cnt = {}; for (const h of m.hold) { hs[h[1]] = (hs[h[1]] || 0) + h[2] / 1e6; cnt[h[1]] = (cnt[h[1]] || 0) + 1; }
      for (const s of inP) { if (cnt[s] !== m.k[s]) bad.push([m.d, 'cnt', s]); if (m.left === 0 && Math.abs((hs[s] || 0) - m.p[s]) > 2e-5) bad.push([m.d, 'hold', s]); }
      for (const s of Object.keys(hs)) if (!inP.includes(s)) bad.push([m.d, 'extra', s]);
      const sum = m.hold.reduce((a, h) => a + h[2], 0) / 1e6 + m.left; if (Math.abs(sum - 1) > 3e-5) bad.push([m.d, 'sum', sum]);
      if (Math.max(...m.hold.map(h => h[2])) > 200001) bad.push([m.d, 'cap']); }
    return {label, win, months, constM, nEl, nbad: bad.length, bad: bad.slice(0, 8)}; };
  // Queue: the next one is submitted when there is room (checked every 40 seconds). An item of q5 is [label, window].
  c9.q5 = c9.q5 || [];
  c9.pump5 = async function () { const out = []; while (this.q5.length) { const [l, w] = this.q5[0]; const res = await this.go5(l, w); if (res.id) { this.q5.shift(); out.push([l, res.id.slice(0, 8), res.dup ? 'dup' : 'new']); } else { out.push(['held', JSON.stringify(res).slice(0, 100)]); break; } } return out; };
  c9.auto5 = function (on) { if (this.timer5) clearInterval(this.timer5); this.timer5 = null; if (on) this.timer5 = setInterval(() => { if (!this.busy5) { this.busy5 = true; this.pump5().then(o => { this.last5 = o; this.busy5 = false; }, e => { this.last5 = {err: String(e)}; this.busy5 = false; }); } }, 40000); return on ? 'auto5 on' : 'auto5 off'; };
  // The compact bundle brought back (v = 8). The v = 7 bundle (bundle5 above) needs five or six chunks for the four groups and two trial runs; this one carries only what is not already held locally:
  // M1 is compared here item by item with F3w@IS of 12-05 (it goes on only if dates, r, rf, spy, gross and the JSON of the monthly records are all the same); that run is already held locally (bundle_W_win.json), so M1 carries statistics only;
  // M2, M3, M4 carry daily returns (× 1e8 rounded; the payload has 8 decimals anyway, and the values are compared before and after rounding), daily stock exposure (× 1e4), monthly target holdings (ticker, sector, weight × 1e6), sector shares (× 1e6) and slots;
  // what M4 shares with M3 is not carried twice: daily returns and exposure are carried from the first trading day that differs (i0), and months whose sector shares, slots and holdings are all the same are recorded as hold = 0.
  // Monthly model records of Groups 3 and 4: the list of eligible ETFs is coded as an index (els); M4 carries the predictions (one number in months where they are all the same), and the weights as "rank − 1" (= weight × n (n − 1) ÷ 2).
  // The monthly list fingerprints of the four groups are compared here and the number of differing months is brought back. Also carried: the list of this batch's backtests (att5) and the checks made on the page (notes.a5chk, a5trial). No prices.
  c9.bundle6 = async function (tag) {
    const P = {}; for (const l of ['M1', 'M2', 'M3', 'M4']) { P[l] = await this.getPay(l, 'IS'); if (P[l].err) return {err: l + ': ' + P[l].err}; }
    const F = await this.getPay('F3w', 'IS'); if (F.err) return {err: 'F3w: ' + F.err};
    const J = JSON.stringify, same = {}; for (const k of ['dates', 'r', 'rf', 'spy', 'gross']) same[k] = J(P.M1[k]) === J(F[k]); same.months = J(P.M1.sector.months) === J(F.sector.months);
    if (Object.values(same).some(v => !v)) return {err: 'M1 is not F3w@IS', same};
    for (const l of ['M2', 'M3', 'M4']) for (const k of ['dates', 'rf', 'spy']) if (J(P[l][k]) !== J(P.M1[k])) return {err: l + ' ' + k + ' differs from M1'};
    const ST = ['cagr', 'vol', 'sharpe', 'max_dd', 'avg_exposure', 'annual_traded_x_nav', 'annual_one_way_turnover', 'fees', 'days', 'rebuilds', 'rebuild_failures', 'risk_data_gaps', 'order_failures', 'spy', 'avg_names_daily', 'avg_names_monthly', 'avg_target_turnover', 'longest_underwater_months', 'daily_vol', 'worst_day'];
    const fp = {}; let fpDiff = 0; for (const l of Object.keys(P)) { fp[l] = []; for (const m of P[l].sector.months) fp[l].push(await this.fpm(m)); }
    for (let i = 0; i < 60; i++) if (new Set(Object.keys(P).map(l => fp[l][i])).size !== 1) fpDiff++;
    const els = [], elIdx = el => { const s = el.join(' '); let i = els.indexOf(s); if (i < 0) { els.push(s); i = els.length - 1; } return i; };
    const out = {v: 8, t: new Date().toISOString(), win: 'IS', n: P.M1.r.length, first: P.M1.dates[0], last: P.M1.dates[P.M1.dates.length - 1],
      m1same: {label: 'F3w', win: 'IS', id: this.run('F3w', 'IS').id, sha: F._sha, same}, fpMonths: fp.M1.length, fpDiff, els, runs: {}};
    for (const l of Object.keys(P)) {
      const p = P[l], r = this.run(l, 'IS'), stats = {}; for (const k of ST) stats[k] = p.stats[k];
      const o = out.runs[l] = {id: r.id, sha: p._sha, saved: p._saved, run: p.run, sec: p.sector.ver, secErrors: p.sector.errors, nav: p.nav, traded: p.traded, boot: {built: p.boot.built, late: p.boot.late}, events: (p.events || []).length, months: p.sector.months.length, stats};
      if (l === 'M1') continue;
      let R = p.r.map(x => Math.round(x * 1e8)), G = p.gross.map(x => Math.round(x * 1e4));
      if (R.some((x, i) => Math.abs(x / 1e8 - p.r[i]) > 1e-12)) return {err: l + ' r is not 8 decimals'};
      if (l === 'M4') { const q = P.M3; let i0 = 0; while (i0 < R.length && p.r[i0] === q.r[i0] && p.gross[i0] === q.gross[i0]) i0++; o.i0 = i0; R = R.slice(i0); G = G.slice(i0); }
      o.r = R; o.g = G; o.ms = [];
      p.sector.months.forEach((m, i) => {
        const x = {d: m.d, sig: m.sig, left: m.left, p: Object.fromEntries(Object.entries(m.p).map(([s, v]) => [s, Math.round(v * 1e6)])), k: m.k, hold: m.hold.map(h => h.slice(0, 3))};
        if (l === 'M4') { const q = P.M3.sector.months[i]; if (J(x.hold) === J(q.hold.map(h => h.slice(0, 3))) && J(m.p) === J(q.p) && J(m.k) === J(q.k) && m.left === q.left && m.d === q.d) { x.hold = 0; delete x.p; delete x.k; } }
        if (m.ml) { const n = m.ml.el.length; x.ml = {e: elIdx(m.ml.el), fit: m.ml.fit, c: m.ml.const};
          if (m.ml.kind === 'en') { if (m.ml.const) x.ml.s = m.ml.sc[0]; else { x.ml.s = m.ml.sc; x.ml.q = m.ml.w.map(w => Math.round(w * n * (n - 1)) / 2); } } }
        o.ms.push(x);
      });
      if (p.ml) o.ml = {kind: p.ml.kind, err: p.ml.err, ic: p.ml.ic, models: (p.ml.models || []).map(x => ({asof: x.asof, alpha: x.alpha, cv_mse: x.cv_mse, folds: (x.folds || []).length, validation_rows: x.validation_rows, train_rows: x.train_rows, train_dates: x.train_dates, train_first: x.train_first, train_last: x.train_last, label_end: x.label_end, coef: x.coef, intercept: x.intercept, all_zero: x.all_zero, iterations: x.iterations, rows_sha: String(x.rows_sha256).slice(0, 16), libraries: x.libraries}))};
    }
    out.meta = {att: await this.att5(), chk: this.notes.a5chk, trial: this.notes.a5trial};
    return this.pack(out, tag);
  };
  c9.save();
  return 'c9 a5 ready: runs ' + c9.runs.length + ', a5 ' + c9.runs.filter(r => r.a5).length + ', limit ' + c9.limit + ', pidC ' + c9.pidC + ', cidC5 ' + String(c9.cidC5).slice(0, 12) + ', cidC6 ' + String(c9.cidC6).slice(0, 12);
})()
