// Round 11/12 helper for the QuantConnect web page (logged in). Paste into the browser console on quantconnect.com.
// It calls the site's own /api/v2 endpoints with the session cookie: upload, compile, submit backtests with
// parameters {v, label, start, end}, poll, read the gzip+base64 payload from the logs (R11M / R11P lines), and
// compute statistics in the page. State is kept in localStorage['r11state'] (Round 12: the same code with
// 'r11' replaced by 'r12'). Sharpe ratio = mean daily excess return over BIL-like rf / sd * sqrt(252).
(() => {
  const qc = async (path, body) => (await fetch('/api/v2/' + path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body || {})})).json();
  const st = JSON.parse(localStorage.getItem('r11state') || 'null') || {};
  const r = Object.assign({runs: [], queue: [], limit: 2}, st);
  r.qc = qc;
  r.save = function () { const k = {}; for (const x of ['pid', 'cid', 'runs', 'queue', 'limit']) k[x] = this[x]; localStorage.setItem('r11state', JSON.stringify(k)); };
  r.put = async function (name, text) {
    let a = await qc('files/create', {projectId: this.pid, name, content: text});
    if (!a.success) a = await qc('files/update', {projectId: this.pid, name, content: text});
    const back = await qc('files/read', {projectId: this.pid, name});
    return [name, a.success, ((back.files || [])[0] || {}).content === text];
  };
  r.compile = async function () {
    const cc = await qc('compile/create', {projectId: this.pid}); if (!cc.compileId) return {err: JSON.stringify(cc).slice(0, 400)};
    for (let k = 0; k < 30; k++) { const x = await qc('compile/read', {projectId: this.pid, compileId: cc.compileId}); if (x.state === 'BuildSuccess') { this.cid = cc.compileId; this.save(); return {id: cc.compileId}; } if (x.state === 'BuildError') return {err: JSON.stringify(x.logs || x).slice(0, 1500)}; await new Promise(z => setTimeout(z, 2000)); }
    return {pending: cc.compileId};
  };
  r.nodes = async function () {
    const nd = await qc('projects/nodes/read', {projectId: this.pid});
    const bt = (nd.nodes && nd.nodes.backtest) || [];
    return {all: bt.length, busy: bt.filter(n => n.busy).length, detail: bt.map(n => [n.name, n.busy, n.usedBy, n.projectId]), mineRunning: this.runs.filter(x => !x.done).length};
  };
  r.submit = async function (label, v, start, end) {
    const b = await qc('backtests/create', {projectId: this.pid, compileId: this.cid, backtestName: 'R11 ' + label, parameters: {v, label, start, end}});
    if (!(b.success && b.backtest)) return {err: JSON.stringify(b.errors || b).slice(0, 300)};
    this.runs.push({label, v, start, end, id: b.backtest.backtestId, cid: this.cid, t: new Date().toISOString()}); this.save();
    return {id: b.backtest.backtestId};
  };
  r.status = async function () {
    for (const x of this.runs) {
      if (x.done) continue;
      const j = await qc('backtests/read', {projectId: this.pid, backtestId: x.id});
      const b = j.backtest || j; x.status = b.status; x.progress = b.progress;
      if (b.completed || /Completed|Error|Runtime/.test(b.status || '')) { x.done = true; x.err = (b.error || b.stacktrace || '').slice(0, 600); x.end_t = new Date().toISOString(); }
    }
    this.save();
    return this.runs.filter(x => !x.done).map(x => [x.label, x.progress]);
  };
  r.pump = async function () {
    await this.status(); const out = [];
    while (this.queue.length && this.runs.filter(x => !x.done).length < this.limit) {
      const [label, v, start, end] = this.queue[0];
      const s = await this.submit(label, v, start, end);
      if (s.id) { this.queue.shift(); this.save(); out.push(label); } else { out.push('ERR ' + s.err); break; }
    }
    return out;
  };
  r.lines = async function (id, query) {
    let all = [], start = 0;
    for (let k = 0; k < 60; k++) { const lg = await qc('backtests/read/log', {projectId: this.pid, backtestId: id, start, end: start + 100, query}); const p = lg.logs || []; all = all.concat(p); if (p.length < 100) break; start += 100; }
    return all.map(s => String(s).replace(/^\S+ \S+ /, ''));
  };
  r.pay = {};
  r.payload = async function (label) {
    if (this.pay[label]) return this.pay[label];
    const x = this.runs.filter(z => z.label === label && z.done && !z.void).slice(-1)[0]; if (!x) return {err: 'no run ' + label};
    const lines = await this.lines(x.id, 'R11');
    const head = lines.find(s => /^R11M\|/.test(s)); if (!head) return {err: 'no R11M', n: lines.length, e: x.err};
    const [, n, len] = head.split('|');
    const parts = lines.filter(s => /^R11P\|/.test(s)).map(s => s.split('|')).sort((a, b) => a[1].localeCompare(b[1])).map(p => p[2]);
    const b64 = parts.join(''); if (b64.length !== Number(len)) return {err: 'len ' + b64.length + ' vs ' + len + ' parts ' + parts.length + '/' + n};
    const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
    const text = await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
    const p = JSON.parse(text); this.pay[label] = p; return p;
  };
  const perf = (r, rf) => {
    let w = 1, peak = 1, mdd = 0; const n = r.length; let s = 0, s2 = 0, e = 0, e2 = 0;
    for (let i = 0; i < n; i++) { w *= 1 + r[i]; peak = Math.max(peak, w); mdd = Math.max(mdd, 1 - w / peak); s += r[i]; s2 += r[i] * r[i]; const x = r[i] - rf[i]; e += x; e2 += x * x; }
    const sd = Math.sqrt((s2 - s * s / n) / (n - 1)), esd = Math.sqrt((e2 - e * e / n) / (n - 1));
    return {ret: w - 1, cagr: Math.pow(w, 252 / n) - 1, vol: sd * Math.sqrt(252), sharpe: (e / n) / esd * Math.sqrt(252), mdd};
  };
  r.perf = perf;
  r.slice = function (p, a, b) { const i = p.dates.findIndex(d => d >= a); let j = p.dates.length; for (let k = p.dates.length - 1; k >= 0; k--) if (p.dates[k] <= b) { j = k + 1; break; } return {r: p.r.slice(i, j), rf: p.rf.slice(i, j), spy: p.spy.slice(i, j), el: p.el.slice(i, j), es: p.es.slice(i, j), p: p.p.slice(i, j), dates: p.dates.slice(i, j)}; };
  r.stats = async function (label, a, b) {
    const p = await this.payload(label); if (p.err) return p;
    const s = this.slice(p, a || '0000', b || '9999'); const f = perf(s.r, s.rf), g = perf(s.spy, s.rf);
    const m = x => x.reduce((u, v) => u + v, 0) / x.length;
    return {label, n: s.r.length, cagr: +(100 * f.cagr).toFixed(2), sharpe: +f.sharpe.toFixed(3), mdd: +(100 * f.mdd).toFixed(1), vol: +(100 * f.vol).toFixed(1), ret: +(100 * f.ret).toFixed(1), el: +(100 * m(s.el)).toFixed(1), es: +(100 * m(s.es)).toFixed(1), panic: +(100 * m(s.p)).toFixed(1), spy: [+(100 * g.cagr).toFixed(2), +g.sharpe.toFixed(3), +(100 * g.mdd).toFixed(1)]};
  };
  r.years = async function (label) {
    const p = await this.payload(label); if (p.err) return p; const out = {};
    for (let i = 0; i < p.dates.length; i++) { const y = p.dates[i].slice(0, 4); out[y] = out[y] || [1, 1]; out[y][0] *= 1 + p.r[i]; out[y][1] *= 1 + p.spy[i]; }
    const o = {}; for (const y in out) o[y] = [+(100 * (out[y][0] - 1)).toFixed(1), +(100 * (out[y][1] - 1)).toFixed(1)]; return o;
  };
  // Paired circular block bootstrap of the Sharpe-ratio difference (21-day blocks, fixed seed).
  r.boot = async function (la, lb, a0, b0, draws) {
    const pa = await this.payload(la), pb = await this.payload(lb); if (pa.err || pb.err) return {err: (pa.err || '') + (pb.err || '')};
    const A = this.slice(pa, a0 || '0000', b0 || '9999'), B = this.slice(pb, a0 || '0000', b0 || '9999');
    const map = {}; B.dates.forEach((d, i) => map[d] = i); const idx = A.dates.map((d, i) => [i, map[d]]).filter(x => x[1] !== undefined);
    const ea = idx.map(([i]) => A.r[i] - A.rf[i]), eb = idx.map(([, j]) => B.r[j] - B.rf[j]); const n = ea.length;
    const sh = x => { const m = x.reduce((u, v) => u + v, 0) / x.length; const v = x.reduce((u, w) => u + (w - m) * (w - m), 0) / (x.length - 1); return m / Math.sqrt(v) * Math.sqrt(252); };
    const d0 = sh(ea) - sh(eb); const ds = []; let seed = 12345; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
    for (let k = 0; k < (draws || 2000); k++) { const xa = [], xb = []; while (xa.length < n) { const s = Math.floor(rnd() * n); for (let t = 0; t < 21 && xa.length < n; t++) { xa.push(ea[(s + t) % n]); xb.push(eb[(s + t) % n]); } } ds.push(sh(xa) - sh(xb)); }
    ds.sort((u, v) => u - v);
    return {diff: +d0.toFixed(3), lo: +ds[Math.floor(0.025 * ds.length)].toFixed(3), hi: +ds[Math.floor(0.975 * ds.length)].toFixed(3), n};
  };
  window.r11 = r;
  return 'r11 ready, runs ' + r.runs.length + ', queue ' + r.queue.length;
})()
