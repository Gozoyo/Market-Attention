// Round 9 stage C: small tools run inside a logged-in quantconnect.com page (injected with the javascript_tool of Claude in Chrome).
// Only the site's own endpoints are called (cookie login); no account is created and no key is generated. State is kept in localStorage under r9cstate (separate from stage A's r9state).
// Node rule: before submitting, count this account's running backtest nodes; with the one to submit they must not exceed 3; stage C itself runs at most c9.limit at a time.
(() => {
  const qc = async (path, body) => (await fetch('/api/v2/' + path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body || {})})).json();
  const st = JSON.parse(localStorage.getItem('r9cstate') || 'null') || {};
  const c9 = Object.assign({pidA: 40431304, runs: [], queue: [], limit: 1, plan: {}}, st, {pay: {}, files: {}});
  c9.save = function () { const keep = {}; for (const k of ['pidA', 'pidC', 'pidR', 'cidC', 'cidR', 'runs', 'queue', 'limit', 'plan', 'hashes', 'auto_on']) if (this[k] !== undefined) keep[k] = this[k]; localStorage.setItem('r9cstate', JSON.stringify(keep)); };
  c9.sha = async (text) => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)))).map(b => b.toString(16).padStart(2, '0')).join('');
  c9.race = (p, ms) => Promise.race([p, new Promise(r => setTimeout(() => r({timeout: 1}), ms))]);
  // Local files into the page: a file input is put in the page, filled with Chrome's file_upload, then read as text.
  c9.input = function () { let el = document.getElementById('c9in'); if (!el) { el = document.createElement('input'); el.type = 'file'; el.multiple = true; el.id = 'c9in'; el.setAttribute('aria-label', 'c9 upload'); document.body.prepend(el); } return 'input ready'; };
  c9.read = async function () { const out = []; for (const f of document.getElementById('c9in').files) { const t = await f.text(); this.files[f.name] = t; out.push([f.name, t.length, (await this.sha(t)).slice(0, 12)]); } return out; };
  // Copy all files of one project into another (contents unchanged); returns the hash of every file.
  c9.copyProject = async function (from, to, skip) {
    const src = await qc('files/read', {projectId: from}); const out = [];
    for (const f of (src.files || [])) {
      if ((skip || []).includes(f.name)) continue;
      let r = await qc('files/create', {projectId: to, name: f.name, content: f.content});
      if (!r.success) r = await qc('files/update', {projectId: to, name: f.name, content: f.content});
      out.push([f.name, f.content.length, (await this.sha(f.content)).slice(0, 12), r.success ? 1 : 0]);
    }
    return out;
  };
  c9.put = async function (pid, name, text) {
    let r = await qc('files/create', {projectId: pid, name, content: text});
    if (!r.success) r = await qc('files/update', {projectId: pid, name, content: text});
    const back = await qc('files/read', {projectId: pid, name});
    const got = ((back.files || [])[0] || {}).content;
    return [name, r.success ? 1 : 0, got === text ? 'same' : 'DIFF', (await this.sha(text)).slice(0, 12)];
  };
  c9.compile = async function (pid) {
    const cc = await qc('compile/create', {projectId: pid}); if (!cc.compileId) return {err: JSON.stringify(cc).slice(0, 300)};
    for (let k = 0; k < 12; k++) { const r = await qc('compile/read', {projectId: pid, compileId: cc.compileId}); if (r.state === 'BuildSuccess') return {id: cc.compileId}; if (r.state === 'BuildError') return {err: JSON.stringify(r.logs || r).slice(0, 600)}; await new Promise(z => setTimeout(z, 2500)); }
    return {pending: cc.compileId};
  };
  c9.nodes = async function () {
    const nd = await qc('projects/nodes/read', {projectId: this.pidA});
    const busy = ((nd.nodes && nd.nodes.backtest) || []).filter(n => n.busy);
    const all = ((nd.nodes && nd.nodes.backtest) || []).length;
    const ours = busy.filter(n => /^ACCOUNT_NAME/.test(n.usedBy || '')).map(n => Number(n.projectId));
    return {all, busy: busy.length, ours, mine: ours.filter(p => p === this.pidC || p === this.pidR).length};
  };
  // Submit one backtest. Nodes are counted first: this account's running ones + 1 must not exceed 3, and stage C's own must not exceed limit.
  c9.submit = async function (pid, cid, label, name, parameters, win) {
    const nd = await this.nodes();
    if (nd.ours.length >= 3 || nd.mine >= this.limit) return {held: nd};
    const b = await qc('backtests/create', {projectId: pid, compileId: cid, backtestName: name, parameters});
    if (!(b.success && b.backtest)) return {err: JSON.stringify(b.errors || b).slice(0, 200)};
    this.runs.push({label, win, name, params: parameters, id: b.backtest.backtestId, pid, cid, d: new Date().toISOString()}); this.save();
    return {id: b.backtest.backtestId};
  };
  c9.RUN = 'F1|dv=0.5,gpa=0.25,accr=0.25|p50_k15_b30_cap20';
  c9.go = function (label, sec, win) { return this.submit(this.pidC, this.cidC, label, 'R9C ' + label + ' ' + win, {run: this.RUN + '@' + win, ver: 'V2-0', fill: 'A', sw: 'none', act: 'L2', label, sec}, win); };
  c9.status = async function () {
    const out = [];
    for (const r of this.runs) {
      if (r.done) { out.push([r.label, r.win, r.status === 'Completed.' ? 'ok' : r.status]); continue; }
      const j = await qc('backtests/read', {projectId: r.pid, backtestId: r.id});
      const b = j.backtest || j; r.status = b.status; r.progress = b.progress;
      if (b.completed || /Completed|Error/.test(b.status || '')) { r.done = true; r.err = (b.error || '').slice(0, 300); r.seen = new Date().toISOString(); }
      out.push([r.label, r.win, b.status, b.progress]);
    }
    this.save(); return out;
  };
  // Queue: [label, sec, win]. The next one is submitted when there is room.
  c9.pump = async function () {
    const out = []; await this.status();
    while (this.queue.length) {
      const [label, sec, win] = this.queue[0];
      const res = await this.go(label, sec, win);
      if (res.id) { const q = JSON.parse(localStorage.getItem('r9cstate')).queue; this.queue = q.slice(1); this.save(); out.push([label, res.id.slice(0, 8)]); } else { out.push(['held', JSON.stringify(res).slice(0, 120)]); break; }
    }
    return out;
  };
  c9.tick = async function () { const o = {t: new Date().toTimeString().slice(0, 8)}; o.pump = await this.race(this.pump(), 20000); o.run = this.runs.filter(r => !r.done).map(r => [r.label, r.progress]); o.err = this.runs.filter(r => r.done && r.status !== 'Completed.' && !r.void).map(r => [r.label, r.win, r.status, (r.err || '').slice(0, 80)]); o.q = this.queue.length; return o; };
  c9.auto = function (on) { if (this.timer) clearInterval(this.timer); this.timer = null; this.auto_on = !!on; this.save(); if (on) this.timer = setInterval(() => { if (!this.busy) { this.busy = true; this.tick().then(o => { this.last = o; this.busy = false; }, e => { this.last = {err: String(e)}; this.busy = false; }); } }, 45000); return on ? 'auto on' : 'auto off'; };
  c9.lines = async function (pid, bt, query, max) {
    let all = [], start = 0;
    for (let k = 0; k < (max || 80); k++) {
      const lg = await qc('backtests/read/log', {projectId: pid, backtestId: bt, start, end: start + 100, query});
      const part = lg.logs || []; all = all.concat(part); if (part.length < 100) break; start += 100;
    }
    return all.map(x => String(x).replace(/^\S+ \S+ /, ''));
  };
  c9.run = function (label, win) { return this.runs.filter(x => x.label === label && (!win || x.win === win) && !x.void).slice(-1)[0]; };
  // The result payload the engine writes to the log (R7M header + R7O chunks, gzip + base64): joined, decompressed, hash checked.
  c9.payloadOf = async function (pid, bt) {
    const lines = await this.lines(pid, bt, 'R7');
    const head = (lines.find(x => /^R7M\|/.test(x)) || '').split('|');
    if (head.length < 7) return {err: 'no R7M', n: lines.length};
    const b64 = lines.filter(x => /^R7O\|/.test(x)).map(x => x.split('|')).sort((a, b) => a[1].localeCompare(b[1])).map(p => p[2]).join('');
    if (b64.length !== Number(head[5])) return {err: 'length ' + b64.length + ' vs ' + head[5]};
    const bin = Uint8Array.from(atob(b64), ch => ch.charCodeAt(0));
    const text = await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
    const sha = await this.sha(text);
    if (sha !== head[3]) return {err: 'sha mismatch'};
    const p = JSON.parse(text); p._sha = sha; p._saved = head[7]; return p;
  };
  c9.getPay = async function (label, win) {
    const k = label + '|' + win; if (this.pay[k]) return this.pay[k];
    const r = this.run(label, win); if (!r) return {err: 'no run ' + k};
    const p = await this.payloadOf(r.pid, r.id); if (!p.err) this.pay[k] = p; return p;
  };
  c9.cmp = function (a, b) {
    const n = Math.min(a.r.length, b.r.length); let d5 = 0, mx = 0, g = 0, rf = 0, spy = 0; const days = [];
    for (let i = 0; i < n; i++) { const x = Math.abs(a.r[i] - b.r[i]); if (x > mx) mx = x; if (Math.round(a.r[i] * 1e5) !== Math.round(b.r[i] * 1e5)) { d5++; if (days.length < 8) days.push(a.dates[i]); } if (Math.abs(a.gross[i] - b.gross[i]) > 1e-9) g++; rf = Math.max(rf, Math.abs(a.rf[i] - b.rf[i])); spy = Math.max(spy, Math.abs(a.spy[i] - b.spy[i])); }
    return {na: a.r.length, nb: b.r.length, sameDates: a.dates.join() === b.dates.join(), d5, mx, days, gross: g, rf, spy, nav: [a.nav, b.nav], sharpe: [a.stats.sharpe, b.stats.sharpe], cagr: [a.stats.cagr, b.stats.cagr], mdd: [a.stats.max_dd, b.stats.max_dd], fees: [a.stats.fees, b.stats.fees]};
  };
  c9.b64 = (u8) => { let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); return btoa(s); };
  // Any JSON compressed to gzip + base64 chunks, shown on the page with show(k), then read with get_page_text.
  c9.pack = async function (obj, tag) {
    const text = typeof obj === 'string' ? obj : JSON.stringify(obj), sha = await this.sha(text);
    const buf = new Uint8Array(await new Response(new Blob([text]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer());
    const b64 = this.b64(buf), blocks = []; for (let i = 0; i < b64.length; i += 44000) blocks.push(b64.slice(i, i + 44000));
    this.out = {tag, blocks, sha}; return {tag, sha, n: blocks.length, len: b64.length, textLen: text.length};
  };
  c9.show = function (k) { const b = this.out; document.body.innerHTML = '<pre id="c9pre" style="white-space:pre-wrap;word-break:break-all"></pre>'; document.getElementById('c9pre').textContent = 'BEGINB64 ' + b.tag + ' ' + k + '\n' + b.blocks[k] + '\nENDB64'; return b.blocks[k].length; };
  window.qc = qc; window.c9 = c9; c9.save();
  return 'c9 ready: runs ' + c9.runs.length + ', queue ' + c9.queue.length;
})()
