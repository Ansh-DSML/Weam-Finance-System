/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/sandbox.js
 * DOES: The royalty sandbox: three example units, an editable "reported" figure per unit, and the match result from the reconciliation service.
 * HOLDS: GET /reconciliation/sample, debounced POST /reconciliation/match with numbered requests (a late answer never overwrites a newer one), input checks, plain-language
 *       errors for 413/422/429/5xx/network, status chips that never rely on colour alone, a reset button, the optional demo-only CSV drop zone (read in the browser, sent for
 *       matching, never stored, 200 KB limit), a polite summary for screen readers, and one sandbox_run event per burst (rates and counts only). All text is written with
 *       textContent.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-weam-sandbox]');
  if (!root) return;
  var base = (window.WEAM && window.WEAM.apiBase) || '/api/v1';
  var table = root.querySelector('[data-sb-table]');
  var summary = root.querySelector('[data-sb-summary]');
  var royalty = root.querySelector('[name=royalty_pct]');
  var tolerance = root.querySelector('[name=tolerance_pct]');
  var MAX_BYTES = 200000, SHOW_ROWS = 50, MAX_AMOUNT = 1e12;
  var sample = null, mode = 'sample', csvText = '', seq = 0, timer, lastEvent = 0, eventTimer;
  var money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
  var CHIP = { matched: ['Matched', 'ok'], variance: ['Variance', 'warn'], needs_review: ['Needs review', 'review'] };

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
  function usd(s) { return money.format(Number(s)); }
  function say(text, bad) { summary.textContent = text; summary.classList.toggle('is-error', !!bad); }
  function rules() { return { royalty_pct: royalty.value === '' ? '' : String(Number(royalty.value)), tolerance_pct: tolerance.value === '' ? '' : String(Number(tolerance.value)) }; }
  function rulesProblem() {
    var r = Number(royalty.value), t = Number(tolerance.value);
    if (royalty.value === '' || !isFinite(r) || r < 0 || r > 100) return 'Enter a royalty rate from 0 to 100.';
    if (tolerance.value === '' || !isFinite(t) || t < 0 || t > 20) return 'Enter a tolerance from 0 to 20.';
    return '';
  }

  /* ---------- drawing ----------
     The example table is built once; an answer only fills the result cells. The inputs are never rebuilt while someone types in them. */
  function head(cols) { var tr = el('tr'); cols.forEach(function (c) { var th = el('th', null, c); th.scope = 'col'; tr.appendChild(th); }); var h = el('thead'); h.appendChild(tr); return h; }
  var COLS = ['Unit', 'Reported', 'System', 'Deposits', 'Variance', 'Status', 'Royalty shortfall'];
  var FILE_COLS = ['Unit', 'Evidence used', 'Variance', 'Status', 'Royalty shortfall'];
  function caption() { return el('caption', 'sr-only', 'Reported, system and deposit figures per unit, with the variance weam|FinanceOS finds'); }

  function build(units) {
    var body = el('tbody');
    units.forEach(function (u, i) {
      var tr = el('tr'), name = el('th', null, u.unit);
      name.scope = 'row'; tr.appendChild(name);
      var rep = el('td'), inp = el('input');
      inp.type = 'number'; inp.min = '0'; inp.max = String(MAX_AMOUNT); inp.step = 'any'; inp.inputMode = 'decimal'; inp.value = u.reported;
      inp.setAttribute('aria-label', 'Reported sales for ' + u.unit); inp.setAttribute('data-unit-index', String(i)); rep.appendChild(inp); tr.appendChild(rep);
      tr.appendChild(el('td', null, usd(u.system)));
      tr.appendChild(el('td', null, usd(u.deposits)));
      ['variance', 'status', 'shortfall'].forEach(function (k) { var c = el('td', null, '...'); c.setAttribute('data-cell', k); tr.appendChild(c); });
      body.appendChild(tr);
    });
    table.textContent = '';
    table.appendChild(caption()); table.appendChild(head(COLS)); table.appendChild(body);
  }
  function chipFor(r) {
    var span = el('span'), chip = CHIP[r.status] || [r.status, 'review'];
    span.appendChild(el('span', 'chip chip--' + chip[1], chip[0]));
    if (r.flags && r.flags.indexOf('system_vs_deposits_disagree') >= 0) span.appendChild(el('span', 'chip__why', 'System and bank disagree'));
    return span;
  }
  function fill(results) {
    [].slice.call(table.querySelectorAll('tbody tr')).forEach(function (tr, i) {
      var r = results[i]; if (!r) return;
      tr.querySelector('[data-cell=variance]').textContent = usd(r.variance) + ' (' + Number(r.variance_pct).toFixed(2) + '%)';
      var s = tr.querySelector('[data-cell=status]'); s.textContent = ''; s.appendChild(chipFor(r));
      tr.querySelector('[data-cell=shortfall]').textContent = usd(r.royalty_shortfall);
    });
  }
  function buildFile(results) {                                       // an uploaded file: the service answers with the evidence it used, so that is what is shown
    var body = el('tbody');
    results.slice(0, SHOW_ROWS).forEach(function (r) {
      var tr = el('tr'), name = el('th', null, r.unit); name.scope = 'row'; tr.appendChild(name);
      tr.appendChild(el('td', null, usd(r.evidence)));
      tr.appendChild(el('td', null, usd(r.variance) + ' (' + Number(r.variance_pct).toFixed(2) + '%)'));
      var s = el('td'); s.appendChild(chipFor(r)); tr.appendChild(s);
      tr.appendChild(el('td', null, usd(r.royalty_shortfall)));
      body.appendChild(tr);
    });
    table.textContent = '';
    table.appendChild(caption()); table.appendChild(head(FILE_COLS)); table.appendChild(body);
    if (results.length > SHOW_ROWS) {
      var tf = el('tfoot'), tr2 = el('tr'), td = el('td', null, 'and ' + (results.length - SHOW_ROWS) + ' more rows are included in the totals');
      td.colSpan = FILE_COLS.length; tr2.appendChild(td); tf.appendChild(tr2); table.appendChild(tf);
    }
  }

  function totalsSentence(s) {
    var n = s.units + (s.units === 1 ? ' unit' : ' units');
    var parts = [s.matched + ' matched', s.variance + ' with a variance', s.needs_review + ' needing review'];
    return n + ': ' + parts.join(', ') + '. Total royalty shortfall ' + usd(s.total_royalty_shortfall) + '.';
  }

  /* ---------- talking to the service ---------- */
  function problem(r) {
    if (r.status === 429) return 'That is a lot of changes at once. Wait a moment and try again.';
    if (r.status === 413) return r.detail || 'That is more than this demo takes.';
    if (r.status === 422) return typeof r.detail === 'string' ? r.detail : 'Check the figures: amounts must be numbers from 0 up.';
    return 'The sandbox is unavailable right now. Please try again.';
  }
  function call(path, body) {
    return fetch(base + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { return r.ok ? j : Promise.reject({ status: r.status, detail: j && j.detail }); });
    });
  }
  function currentUnits() {
    return sample.units.map(function (u, i) {
      var inp = table.querySelector('input[data-unit-index="' + i + '"]');
      return { unit: u.unit, period: u.period, reported: inp ? inp.value : u.reported, system: u.system, deposits: u.deposits };
    });
  }
  function inputsProblem(units) {
    for (var i = 0; i < units.length; i++) {
      var v = units[i].reported, n = Number(v);
      var inp = table.querySelector('input[data-unit-index="' + i + '"]');
      var bad = v === '' || !isFinite(n) || n < 0 || n > MAX_AMOUNT;
      if (inp) inp.setAttribute('aria-invalid', String(bad));
      if (bad) return 'Enter a reported amount of 0 or more for ' + units[i].unit + '.';
    }
    return '';
  }

  function run(announce) {
    var mine = ++seq, p = rulesProblem();
    if (p) { say(p, true); return; }
    if (mode === 'csv') {
      root.setAttribute('aria-busy', 'true');
      call('/reconciliation/match-csv', { rules: rules(), csv_text: csvText }).then(function (j) { if (mine === seq) showCsv(j); }, function (e) { if (mine === seq) say(problem(e), true); })
        .then(function () { if (mine === seq) root.removeAttribute('aria-busy'); });
      return;
    }
    var units = currentUnits(), up = inputsProblem(units);
    if (up) { say(up, true); return; }
    root.setAttribute('aria-busy', 'true');
    call('/reconciliation/match', { rules: rules(), units: units }).then(function (j) {
      if (mine !== seq) return;                                       // the visitor changed something since: this answer is out of date
      fill(j.results);
      say(totalsSentence(j.summary), false);
      track(j.summary, units.length);
    }, function (e) { if (mine === seq) say(problem(e), true); }).then(function () { if (mine === seq) root.removeAttribute('aria-busy'); });
  }
  function showCsv(j) {
    buildFile(j.results);
    say('Your file. ' + totalsSentence(j.summary), false);
    track(j.summary, j.summary.units);
  }

  function track(s, n) {                                           // counts only, at most one event every 30 s
    clearTimeout(eventTimer);
    eventTimer = setTimeout(function () {
      if (Date.now() - lastEvent < 30000 || !window.weamTrack) return;
      lastEvent = Date.now();
      window.weamTrack('sandbox_run', { units: n, variance: s.variance, needs_review: s.needs_review, source: mode });
    }, 1500);
  }

  /* ---------- wiring ---------- */
  function schedule() { seq++; clearTimeout(timer); timer = setTimeout(function () { run(true); }, 350); }     // seq++ drops any answer still on its way for the old figures
  root.addEventListener('input', function (e) {
    if (e.target.matches('input[data-unit-index], [name=royalty_pct], [name=tolerance_pct]')) schedule();
  });
  root.querySelector('[data-sb-reset]').addEventListener('click', function () {
    mode = 'sample'; royalty.value = sample.rules.royalty_pct; tolerance.value = sample.rules.tolerance_pct;
    build(sample.units); run(true);
  });

  var file = root.querySelector('[data-sb-file]'), drop = root.querySelector('[data-sb-drop]');
  function readFile(f) {
    if (!f) return;
    if (f.size > MAX_BYTES) { say('That file is larger than this demo takes (200 KB).', true); return; }
    var reader = new FileReader();
    reader.onload = function () { csvText = String(reader.result || ''); mode = 'csv'; run(true); };
    reader.onerror = function () { say('That file could not be read.', true); };
    reader.readAsText(f);
  }
  file.addEventListener('change', function () { readFile(file.files && file.files[0]); });
  ['dragenter', 'dragover'].forEach(function (n) { drop.addEventListener(n, function (e) { e.preventDefault(); drop.classList.add('is-over'); }); });
  ['dragleave', 'drop'].forEach(function (n) { drop.addEventListener(n, function (e) { e.preventDefault(); drop.classList.remove('is-over'); }); });
  drop.addEventListener('drop', function (e) { readFile(e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]); });

  fetch(base + '/reconciliation/sample').then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (j) {
    sample = j; royalty.value = j.rules.royalty_pct; tolerance.value = j.rules.tolerance_pct;
    build(j.units); run(false);
  }).catch(function () { say('The sandbox is unavailable right now. Please try again.', true); });
})();
