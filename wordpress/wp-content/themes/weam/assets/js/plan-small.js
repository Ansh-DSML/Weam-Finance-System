/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/plan-small.js
 * DOES: Plays and recomputes the three scenes of the "up to 100 locations" plan page: the problem lines (each icon does its one small thing), the receipt that prints out line by line while twelve monthly sheets slide
 *       out from behind it and the year adds up on an odometer, the ring of tools whose lines draw one by one and then fold into one set of books, and the before and after board.
 * HOLDS: One "when first seen" helper (IntersectionObserver); the receipt (a slider for locations and six price fields, the same arithmetic as weam_stack_total() in inc/plan-data.php: price x locations for each line, the
 *       month, twelve months); the odometer (a column of ten digits per digit, moved by a percentage of its own height so it always stops exactly on a digit, rebuilt when the number gets longer or shorter); the mesh (k tools
 *       on a circle, k(k-1)/2 lines, k spokes to the middle, the same geometry as weam_mesh_point(), a count that runs up and back down, and a button to fold and unfold); the board and the problem lines (add is-play once).
 *       The page is printed finished, so without this file every scene is complete and the controls stay hidden. With reduced motion nothing plays and the controls change the numbers at once. No inline style attribute
 *       (only CSSOM), no library, no network request, nothing stored.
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
  function usd(n) { return '$' + Math.round(n).toLocaleString('en-US'); }
  function tween(from, to, ms, step) {
    if (reduce || ms <= 0) { step(to); return; }
    var t0 = null;
    function frame(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min(1, (ts - t0) / ms), e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      step(Math.round(from + (to - from) * e));
      if (p < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  /* ---- the problem lines: the list is added to is-play once, and each icon does its one small thing ---- */
  function pain(el) { if (!reduce && canIO) whenSeen(el, function () { el.classList.add('is-play'); }); }

  /* ---- the odometer: "$44,160" as columns of digits that roll. Each column holds 0 to 9 stacked, and moves by 10% of its own height per digit. ---- */
  function odoBuild(el, text) {
    el.textContent = '';
    el.setAttribute('role', 'img');
    el.setAttribute('aria-label', text);
    var cols = [];
    for (var i = 0; i < text.length; i++) {
      var ch = text.charAt(i), box = document.createElement('span');
      box.setAttribute('aria-hidden', 'true');
      if (/\d/.test(ch)) {
        var strip = document.createElement('span');
        box.className = 'odo__d';
        strip.className = 'odo__s';
        for (var n = 0; n < 10; n++) { var c = document.createElement('span'); c.textContent = String(n); strip.appendChild(c); }
        strip.style.setProperty('--k', String(cols.length));
        box.appendChild(strip);
        cols.push(strip);
      } else { box.className = 'odo__x'; box.textContent = ch; }
      el.appendChild(box);
    }
    el._cols = cols;
    el._text = text;
  }
  function odoSet(el, text) {
    if (!el._cols || el._text.length !== text.length) odoBuild(el, text);
    el.setAttribute('aria-label', text);
    var digits = text.replace(/\D/g, '');
    el._text = text;
    el._cols.forEach(function (strip, i) { strip.style.setProperty('--d', digits.charAt(i) || '0'); });
  }

  /* ---- scene 1: the receipt, then the year ---- */
  function bill(el) {
    var range = el.querySelector('[data-bill-range]'), ctl = el.querySelector('[data-bill-ctl]'), odo = el.querySelector('[data-odo]');
    var paper = el.querySelector('.rcpt__paper'), monthEl = el.querySelector('[data-bill-month]'), monthsEl = el.querySelector('[data-months]');
    var sheets = el.querySelectorAll('.rcpt__sheets i'), prices = el.querySelectorAll('[data-bill-price]');
    var shown = odo.textContent.trim(), timers = [], last = null;
    odoBuild(odo, shown);
    odoSet(odo, shown);
    function figures() {
      var loc = parseInt(range.value, 10) || 0, month = 0, lines = {};
      each(prices, function (p) {
        var v = Math.min(999, Math.max(0, parseInt(p.value, 10) || 0));
        lines[p.getAttribute('data-bill-price')] = v * loc;
        month += v * loc;
      });
      return { loc: loc, lines: lines, month: month, year: month * 12 };
    }
    function stop() { timers.forEach(clearTimeout); timers = []; }
    function months(n) { monthsEl.textContent = n + (n === 1 ? ' month' : ' months'); }
    function paint(f, rolling) {
      each(el.querySelectorAll('[data-bill-loc]'), function (o) { o.textContent = String(f.loc); });
      each(el.querySelectorAll('[data-bill-sum]'), function (s) { s.textContent = usd(f.lines[s.getAttribute('data-bill-sum')] || 0); });
      monthEl.textContent = usd(f.month);
      paper.setAttribute('aria-label', 'A printed receipt: what six kinds of tool cost each month at ' + f.loc + ' locations, with example prices');
      if (rolling) odo.classList.add('is-roll');
      odoSet(odo, usd(f.year));
      months(12);
    }
    ctl.hidden = false;
    function onInput() { stop(); each(sheets, function (s) { s.classList.add('is-out'); }); last = figures(); paint(last, true); }
    range.addEventListener('input', onInput);
    each(prices, function (p) { p.addEventListener('input', onInput); });
    if (reduce || !canIO) return;
    last = figures();
    odoSet(odo, usd(last.month));                                              // the year starts as one month, then a sheet comes out for each month after it
    months(1);
    whenSeen(el, function () {
      el.classList.add('is-play');
      odo.classList.add('is-roll');
      for (var n = 2; n <= 12; n++) {
        (function (n) {
          timers.push(setTimeout(function () {
            if (sheets.length) sheets[sheets.length - (n - 1)].classList.add('is-out');
            odoSet(odo, usd(last.month * n));
            months(n);
          }, 2600 + (n - 2) * 230));
        })(n);
      }
    });
  }

  /* ---- scene 2: the ring of tools ---- */
  var NAMES = ['Books', 'Bill pay', 'Invoicing', 'Royalties', 'Reporting', 'Bank feeds', 'Expenses', 'Payroll file', 'Tax prep'];
  var NS = 'http://www.w3.org/2000/svg';
  function pt(i, k) {
    var a = -Math.PI / 2 + 2 * Math.PI * i / k;
    return [Math.round((50 + 36 * Math.cos(a)) * 10) / 10, Math.round((50 + 36 * Math.sin(a)) * 10) / 10];
  }
  function line(cls, x1, y1, x2, y2, i) {
    var l = document.createElementNS(NS, 'line');
    l.setAttribute('class', cls);
    l.setAttribute('pathLength', '1');
    l.setAttribute('x1', x1); l.setAttribute('y1', y1); l.setAttribute('x2', x2); l.setAttribute('y2', y2);
    l.style.setProperty('--i', String(i));
    return l;
  }
  function mesh(fig) {
    var edges = fig.querySelector('.mesh__edges'), spokes = fig.querySelector('.mesh__spokes'), nodes = fig.querySelector('.mesh__nodes'), stage = fig.querySelector('.mesh__stage');
    var nEl = fig.querySelector('[data-mesh-n]'), lab = fig.querySelector('[data-mesh-label]'), ctl = fig.querySelector('[data-mesh-ctl]');
    var range = fig.querySelector('[data-mesh-range]'), kOut = fig.querySelector('[data-mesh-k]'), btn = fig.querySelector('[data-mesh-toggle]');
    var k = parseInt(fig.getAttribute('data-k'), 10) || 6, shownN = 0, timer = 0;
    function pairs() { return k * (k - 1) / 2; }
    function build() {
      edges.textContent = ''; spokes.textContent = ''; nodes.textContent = '';
      var n = 0;
      for (var i = 0; i < k; i++) {
        var a = pt(i, k), li = document.createElement('li');
        for (var j = i + 1; j < k; j++) { var b = pt(j, k); edges.appendChild(line('mesh__edge', a[0], a[1], b[0], b[1], n++)); }
        spokes.appendChild(line('mesh__spoke', a[0], a[1], 50, 50, i));
        li.className = 'mesh__node'; li.textContent = NAMES[i];
        li.style.setProperty('--x', String(a[0])); li.style.setProperty('--y', String(a[1])); li.style.setProperty('--i', String(i));
        nodes.appendChild(li);
      }
      kOut.textContent = String(k);
      stage.setAttribute('aria-label', k + ' tools drawn in a ring, with a line between every pair: ' + pairs() + ' connections where two numbers can disagree. They fold into one system in the middle, with no connections left to keep in step.');
    }
    function words() {
      var folded = fig.classList.contains('is-one');
      lab.textContent = folded ? 'connections to keep in step. One set of books.' : 'connections where two numbers can disagree.';
      btn.textContent = folded ? 'Show the tools again' : 'Fold it into one system';
    }
    function count(to, ms) { tween(shownN, to, ms, function (v) { shownN = v; nEl.textContent = String(v); }); }
    function fold(on, ms) {
      clearTimeout(timer);
      fig.classList.remove('is-pre');
      if (!on) fig.classList.add('is-draw'); else fig.classList.remove('is-draw');
      fig.classList.toggle('is-one', on);
      words();
      count(on ? 0 : pairs(), ms);
    }
    build();
    ctl.hidden = false;
    nEl.textContent = '0';
    words();
    btn.addEventListener('click', function () { fold(!fig.classList.contains('is-one'), 900); });
    range.addEventListener('input', function () {
      k = parseInt(range.value, 10) || 6;
      build();
      if (!fig.classList.contains('is-one')) { fig.classList.remove('is-pre'); count(pairs(), 400); }
    });
    if (reduce || !canIO) return;
    fig.classList.remove('is-one');                                             // unfolded and undrawn, until it is seen
    fig.classList.add('is-pre');
    shownN = 0; nEl.textContent = '0'; words();
    whenSeen(fig, function () {
      fold(false, 1500);                                                        // the lines draw one after another and the count runs up ...
      timer = setTimeout(function () { fold(true, 900); }, 3600);               // ... then the tools fold into one set of books and it runs back to nothing
    });
  }

  /* ---- scene 3: the board ---- */
  function flap(el) { if (!reduce && canIO) whenSeen(el, function () { el.classList.add('is-play'); }); }

  each(document.querySelectorAll('[data-play]'), pain);
  each(document.querySelectorAll('[data-bill]'), bill);
  each(document.querySelectorAll('[data-mesh]'), mesh);
  each(document.querySelectorAll('[data-flap]'), flap);
})();
