/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/plan-large.js
 * DOES: Plays and recomputes the three scenes of the "over 100 locations" plan page: the problem lines, the review-load chart (the hours it takes to look at every location by hand against the hours the team has, and where
 *       those hours go), the ranked list that sorts itself from its first order into worst-first, and the dial that shows how many minutes each flagged location gets once every location is checked for the team.
 * HOLDS: One "when first seen" helper (IntersectionObserver); the review-load model, the same arithmetic as weam_attention() in inc/plan-data.php (hours by hand = ceil(locations x minutes / 60); the team has reviewers
 *       x hours; people needed = ceil(locations x minutes / (hours x 60)); flagged = ceil(locations x share / 100); hours on locations with nothing wrong = round((locations - flagged) x minutes / 60); minutes for each
 *       flagged location = floor(capacity / flagged)); the bars (widths set as attributes on the drawn rectangles, grown from the left by CSS when the scene is first seen); the ranked list (each row starts displaced by
 *       its first slot and slides home, then the bars grow and the owners appear); the dial (the same geometry as weam_gauge_geometry()), fed by the weam:plan-load event from the chart. The page is printed finished,
 *       so without this file every scene is complete and the controls stay hidden. With reduced motion nothing grows and the numbers change at once. No inline style attribute (only CSSOM), no library, no network
 *       request, nothing stored.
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
  function tenth(n) { return Math.round(n * 10) / 10; }

  /* ---- the problem lines: the list is added to is-play once, and each icon does its one small thing ---- */
  function pain(el) { if (!reduce && canIO) whenSeen(el, function () { el.classList.add('is-play'); }); }

  /* ---- scene 1: the review-load chart ---- */
  function load(el) {
    var ctl = el.querySelector('[data-load-ctl]'), ins = {};
    each(el.querySelectorAll('[data-load-in]'), function (i) { ins[i.getAttribute('data-load-in')] = i; });
    var m = { loc: +el.getAttribute('data-loc'), people: +el.getAttribute('data-people'), hours: +el.getAttribute('data-hours'), min: +el.getAttribute('data-min'), flag: +el.getAttribute('data-flag') };
    var q = function (k) { return el.querySelector('[data-load-' + k + ']'); };
    var token = 0;

    function model() {
      var need = Math.ceil(m.loc * m.min / 60), team = m.people * m.hours, capacity = m.people * m.hours * 60;
      var flagged = Math.max(1, Math.ceil(m.loc * m.flag / 100)), idle = Math.round(Math.max(0, m.loc - flagged) * m.min / 60);
      return { need: need, team: team, capacity: capacity, people: Math.ceil(m.loc * m.min / (m.hours * 60)), flagged: flagged, idle: idle, gap: Math.max(0, need - idle) };
    }
    function bars(r) {
      var span = Math.max(1, r.need, r.team);
      var fill = tenth(Math.min(r.need, r.team) / span * 100), over = tenth(Math.max(0, r.need - r.team) / span * 100), tick = tenth(r.team / span * 100);
      q('fill').setAttribute('width', String(fill));
      q('over').setAttribute('x', String(fill)); q('over').setAttribute('width', String(over));
      q('tick').setAttribute('x', String(Math.max(0, tenth(tick - 0.4))));
      q('flagbar').setAttribute('width', String(r.need > 0 ? tenth(r.gap / r.need * 100) : 0));
    }
    function words(r, counted) {
      var need = counted && counted.need !== undefined ? counted.need : r.need;
      q('need').textContent = String(need);
      q('team').textContent = String(r.team);
      q('gap').textContent = r.need > r.team ? (r.need - r.team) + ' hours short' : (r.team - r.need) + ' hours to spare';
      q('idlep').textContent = (counted && counted.idle !== undefined ? counted.idle : r.idle) + ' h';
      q('gaph').textContent = String(r.gap);
      q('idle').textContent = String(r.idle);
      q('loc').textContent = String(m.loc);
      q('people').textContent = String(counted && counted.people !== undefined ? counted.people : r.people);
      q('idle2').textContent = String(counted && counted.idle !== undefined ? counted.idle : r.idle);
      var out = el.querySelector('[data-load-out="loc"]');
      if (out) out.textContent = String(m.loc);
      q('say').textContent = 'Looking at all ' + m.loc + ' locations by hand takes ' + r.need + ' hours a month. Your ' + m.people + (m.people === 1 ? ' reviewer has ' : ' reviewers have ') + r.team + '. That takes ' + r.people + ' people, and ' + r.idle + ' of those hours go to locations with nothing wrong.';
    }
    function count(r) {                                                        // the figures run up from nothing while the bars grow
      var id = ++token;
      run(1300, function (p) {
        if (id !== token) return;
        words(r, { need: Math.round(r.need * p), idle: Math.round(r.idle * p), people: Math.round(r.people * p) });
      });
    }
    function paint(announce) {
      var r = model();
      bars(r); words(r);
      if (announce) document.dispatchEvent(new CustomEvent('weam:plan-load', { detail: { loc: m.loc, capacity: r.capacity, min: m.min } }));
      return r;
    }
    ctl.hidden = false;
    function onInput() {
      m.loc = whole(ins.loc, 100, 1000, m.loc); m.people = whole(ins.people, 1, 50, m.people); m.hours = whole(ins.hours, 1, 160, m.hours); m.min = whole(ins.min, 5, 240, m.min);
      token++; paint(true);
    }
    each(Object.keys(ins), function (k) { ins[k].addEventListener('input', onInput); });
    if (reduce || !canIO) return;
    var r0 = model();
    words(r0, { need: 0, idle: 0, people: 0 });                                  // the figures start at nothing; the bars start at nothing (CSS) until the chart is seen
    whenSeen(el.querySelector('.load__chart'), function () { el.classList.add('is-play'); count(r0); });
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
    var base = document.querySelector('[data-load]');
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
      el.querySelector('[data-gauge-look]').textContent = String(d.min);
      svg.setAttribute('aria-label', 'A dial. With every location checked, your review time goes to the ' + f.flagged + ' locations that need a person: ' + f.each + ' minutes each.');
      var from = shown;
      var id = ++tk;
      if (animate) run(1200, function (p) { if (id === tk) { shown = Math.round(from + (f.each - from) * p); vEl.textContent = String(shown); } });
      else { shown = f.each; vEl.textContent = String(shown); }
    }
    ctl.hidden = false;
    range.addEventListener('input', function () { flag = whole(range, 5, 25, flag); paint(true); });
    document.addEventListener('weam:plan-load', function (e) { d.loc = e.detail.loc; d.capacity = e.detail.capacity; d.min = e.detail.min; paint(true); });
    if (reduce || !canIO) return;
    el.classList.add('is-pre');
    shown = 0; vEl.textContent = '0';
    whenSeen(el, function () {
      el.classList.remove('is-pre'); el.classList.add('is-sweep');
      paint(true);
    });
  }

  each(document.querySelectorAll('[data-play]'), pain);
  each(document.querySelectorAll('[data-load]'), load);
  each(document.querySelectorAll('[data-rank]'), rank);
  each(document.querySelectorAll('[data-gauge]'), gauge);
})();
