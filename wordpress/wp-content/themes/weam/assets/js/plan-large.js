/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/plan-large.js
 * DOES: Plays and recomputes the three scenes of the "over 100 locations" plan page: the field of dots (one per location, lit by a review team with fixed hours, swept left to right), the ranked list that sorts itself
 *       from its first order into worst-first, and the dial that shows how many minutes each flagged location gets once every location is checked for the team.
 * HOLDS: One "when first seen" helper (IntersectionObserver); the attention model, the same arithmetic as weam_attention() in inc/plan-data.php (reviewers x hours x 60 minutes of capacity, a proper look costs the
 *       minutes you set, so seen = min(locations, floor(capacity / minutes)); flagged = ceil(locations x share / 100); each = floor(capacity / flagged)); a canvas that draws the dots in a grid with a fixed random order
 *       (so a dot that is lit stays lit as the slider grows), reads its colours from the page's own tokens and redraws on resize; the ranked list (each row starts displaced by its first slot and slides home, then
 *       the bars grow and the owners appear); the dial (the same geometry as weam_gauge_geometry()), fed by the weam:plan-att event from the dot field. The page is printed finished, so without this file every scene is
 *       complete and the controls stay hidden. With reduced motion nothing sweeps and the numbers change at once. No inline style attribute (only CSSOM), no library, no network request, nothing stored.
 */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var canIO = 'IntersectionObserver' in window;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  if (!reduce && canIO) root.classList.add('motion-ready');

  function whenSeen(el, fn) {
    if (!canIO) { fn(); return; }
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); fn(); } }, { threshold: 0.2, rootMargin: '0px 0px -8% 0px' });
    io.observe(el);
  }
  function ease(p) { return p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2; }
  function run(ms, step, done) {                                               // one eased pass from 0 to 1, then done
    if (reduce || ms <= 0) { step(1); if (done) done(); return; }
    var t0 = null;
    function frame(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min(1, (ts - t0) / ms);
      step(ease(p));
      if (p < 1) requestAnimationFrame(frame); else if (done) done();
    }
    requestAnimationFrame(frame);
  }
  function whole(input, lo, hi, fallback) {
    var v = parseInt(input.value, 10);
    return isNaN(v) ? fallback : Math.min(hi, Math.max(lo, v));
  }

  /* ---- scene 1: the dot field ---- */
  var KEYS = (function () {                                                   // a fixed shuffle: dot i has the same key every time, so the lit ones only ever grow
    var out = [], x = 7;
    for (var i = 0; i < 1000; i++) { x = (x * 1103515245 + 12345) % 2147483648; out.push(x); }
    return out;
  })();
  function att(el) {
    var cv = el.querySelector('.att__cv'), ctx = cv.getContext && cv.getContext('2d'), ctl = el.querySelector('[data-att-ctl]');
    if (!ctx) return;
    var ins = {};
    each(el.querySelectorAll('[data-att-in]'), function (i) { ins[i.getAttribute('data-att-in')] = i; });
    var css = getComputedStyle(root);
    var INK = css.getPropertyValue('--ink').trim() || 'rgb(54, 44, 20)', RED = css.getPropertyValue('--red').trim() || 'rgb(232, 103, 65)';
    var m = { loc: +el.getAttribute('data-loc'), people: +el.getAttribute('data-people'), hours: +el.getAttribute('data-hours'), min: +el.getAttribute('data-min') };
    var progress = 1, geo = null, token = 0, litKey = '', lit = null;

    function model() {
      var capacity = m.people * m.hours * 60, seen = Math.min(m.loc, Math.floor(capacity / Math.max(1, m.min)));
      return { capacity: capacity, seen: seen, missed: m.loc - seen };
    }
    function layout() {
      var w = cv.clientWidth || 720, h = Math.round(w / 2), dpr = window.devicePixelRatio || 1;
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var cols = Math.ceil(Math.sqrt(m.loc * w / h)), rows = Math.ceil(m.loc / cols), cell = Math.min(w / cols, h / rows);
      geo = { w: w, h: h, cols: cols, cell: cell, x0: (w - cell * cols) / 2, y0: (h - cell * rows) / 2 };
    }
    function draw() {
      if (!geo) layout();
      var r = model(), i;
      if (litKey !== m.loc + '/' + r.seen) {                                   // which dots are lit only changes when the numbers do, not on every frame of the sweep
        var order = [];
        for (i = 0; i < m.loc; i++) order.push(i);
        order.sort(function (a, b) { return KEYS[a] - KEYS[b]; });
        lit = new Uint8Array(m.loc);
        for (i = 0; i < r.seen; i++) lit[order[i]] = 1;
        litKey = m.loc + '/' + r.seen;
      }
      ctx.clearRect(0, 0, geo.w, geo.h);
      var reveal = progress * geo.cols, radius = geo.cell * 0.34, paths = [new Path2D(), new Path2D(), new Path2D()];
      for (i = 0; i < m.loc; i++) {
        var col = i % geo.cols, row = Math.floor(i / geo.cols), cx = geo.x0 + (col + 0.5) * geo.cell, cy = geo.y0 + (row + 0.5) * geo.cell;
        var p = col + 0.5 <= reveal ? (lit[i] ? 1 : 2) : 0;
        paths[p].moveTo(cx + radius, cy);
        paths[p].arc(cx, cy, radius, 0, 6.2832);
      }
      ctx.globalAlpha = 0.14; ctx.fillStyle = INK; ctx.fill(paths[0]);
      ctx.globalAlpha = 1; ctx.fillStyle = INK; ctx.fill(paths[1]);
      ctx.fillStyle = RED; ctx.fill(paths[2]);
      if (progress > 0 && progress < 1) { ctx.globalAlpha = 0.5; ctx.fillStyle = INK; ctx.fillRect(geo.x0 + reveal * geo.cell - 1.5, 0, 3, geo.h); ctx.globalAlpha = 1; }
    }
    function sweep(ms) {
      var id = ++token;
      run(ms, function (p) { if (id === token) { progress = p; draw(); } });
    }
    function words() {
      var r = model(), q = function (k) { return el.querySelector('[data-att-' + k + ']'); };
      q('people').textContent = String(m.people); q('ppl').textContent = m.people === 1 ? 'reviewer' : 'reviewers';
      q('hours').textContent = String(m.hours); q('seen').textContent = String(r.seen); q('loc').textContent = String(m.loc); q('min').textContent = String(m.min);
      var tail = q('tail');
      tail.textContent = '';
      if (r.missed > 0) {
        var b = document.createElement('b');
        b.className = 'att__miss'; b.setAttribute('data-att-missed', ''); b.textContent = String(r.missed);
        tail.appendChild(b); tail.appendChild(document.createTextNode(' get none.'));
      } else { tail.textContent = 'Every location gets a look.'; }
      var out = el.querySelector('[data-att-out="loc"]');
      if (out) out.textContent = String(m.loc);
      cv.setAttribute('aria-label', m.loc + ' dots, one for each location. ' + r.seen + ' are reviewed this month and ' + r.missed + ' are not.');
      document.dispatchEvent(new CustomEvent('weam:plan-att', { detail: { loc: m.loc, capacity: r.capacity, min: m.min } }));
    }
    ctl.hidden = false;
    function onInput() {
      m.loc = whole(ins.loc, 100, 1000, m.loc); m.people = whole(ins.people, 1, 50, m.people); m.hours = whole(ins.hours, 1, 160, m.hours); m.min = whole(ins.min, 5, 240, m.min);
      geo = null; words();
      if (reduce) { progress = 1; draw(); } else { progress = 0; sweep(700); }
    }
    each(Object.keys(ins), function (k) { ins[k].addEventListener('input', onInput); });
    var wait;
    window.addEventListener('resize', function () { clearTimeout(wait); wait = setTimeout(function () { geo = null; draw(); }, 150); });
    if (reduce || !canIO) { progress = 1; draw(); return; }
    progress = 0; draw();                                                     // faint dots first; the sweep lights them when the field is seen
    whenSeen(el.querySelector('[data-att-field]'), function () { sweep(2000); });
  }

  /* ---- scene 2: the ranked list ---- */
  function rank(fig) {
    var rows = fig.querySelectorAll('.rank__row');
    if (reduce || !canIO) return;
    each(rows, function (row, to) { row.style.setProperty('--d', String((parseInt(row.getAttribute('data-from'), 10) || 0) - to)); });
    fig.classList.add('is-pre');
    whenSeen(fig, function () { fig.classList.remove('is-pre'); fig.classList.add('is-sort'); });
  }

  /* ---- scene 3: the dial ---- */
  function gauge(el) {
    var arc = el.querySelector('[data-gauge-arc]'), ctl = el.querySelector('[data-gauge-ctl]'), range = el.querySelector('[data-gauge-range]');
    var vEl = el.querySelector('[data-gauge-v]'), svg = el.querySelector('.gauge__svg'), mark = el.querySelector('[data-gauge-mark]');
    var base = document.querySelector('[data-att]');
    var d = { loc: base ? +base.getAttribute('data-loc') : 300, capacity: base ? +base.getAttribute('data-people') * +base.getAttribute('data-hours') * 60 : 7200, min: base ? +base.getAttribute('data-min') : 30 };
    var flag = +el.getAttribute('data-flag') || 10, shown = +vEl.textContent || 0, tk = 0;
    function figures() {
      var flagged = Math.max(1, Math.ceil(d.loc * flag / 100));
      return { flagged: flagged, each: Math.floor(d.capacity / flagged) };
    }
    function paint(animate) {
      var f = figures(), v = Math.min(100, Math.max(0, Math.round(f.each / 3 * 10) / 10));
      var a = (135 + 270 * Math.min(1, Math.max(0, d.min / 300))) * Math.PI / 180;
      arc.setAttribute('stroke-dasharray', v + ' 100');
      mark.setAttribute('x1', String(Math.round((100 + 84 * Math.cos(a)) * 10) / 10)); mark.setAttribute('y1', String(Math.round((100 + 84 * Math.sin(a)) * 10) / 10));
      mark.setAttribute('x2', String(Math.round((100 + 104 * Math.cos(a)) * 10) / 10)); mark.setAttribute('y2', String(Math.round((100 + 104 * Math.sin(a)) * 10) / 10));
      el.querySelector('[data-gauge-n]').textContent = String(f.flagged);
      el.querySelector('[data-gauge-loc]').textContent = String(d.loc);
      el.querySelector('[data-gauge-chk]').textContent = d.loc + ' of ' + d.loc;
      el.querySelector('[data-gauge-flag]').textContent = flag + '%';
      svg.setAttribute('aria-label', 'A dial. With every location checked, your review time goes to the ' + f.flagged + ' locations that need a person: ' + f.each + ' minutes each.');
      var from = shown;
      var id = ++tk;
      if (animate) run(1200, function (p) { if (id === tk) { shown = Math.round(from + (f.each - from) * p); vEl.textContent = String(shown); } });
      else { shown = f.each; vEl.textContent = String(shown); }
    }
    ctl.hidden = false;
    range.addEventListener('input', function () { flag = whole(range, 5, 25, flag); paint(true); });
    document.addEventListener('weam:plan-att', function (e) { d.loc = e.detail.loc; d.capacity = e.detail.capacity; d.min = e.detail.min; paint(true); });
    if (reduce || !canIO) return;
    el.classList.add('is-pre');
    shown = 0; vEl.textContent = '0';
    whenSeen(el, function () {
      el.classList.remove('is-pre'); el.classList.add('is-sweep');
      paint(true);
    });
  }

  each(document.querySelectorAll('[data-att]'), att);
  each(document.querySelectorAll('[data-rank]'), rank);
  each(document.querySelectorAll('[data-gauge]'), gauge);
})();
