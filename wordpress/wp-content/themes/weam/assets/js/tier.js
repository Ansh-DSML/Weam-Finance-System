/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/tier.js
 * DOES: Behaviour for the two tier pages: count-up numbers, bars that grow into view, the feature explorer (search, delivery filter, expand all, module index with scroll-spy),
 *       the alerts / KPIs / reports tabs, and the in-page bar's current-section marker.
 * HOLDS: No network, no storage, no tracking. Every default is the finished static page, so with scripting off the whole list is still there (modules are <details>, tabs show in turn).
 *       Respects prefers-reduced-motion: numbers and bars appear at once.
 */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---- reveal: counters, bars, split bar, diagram ---- */
  function countUp(el) {
    var end = parseInt(el.getAttribute('data-count'), 10);
    if (!isFinite(end) || reduce) { return; }
    var t0 = null, dur = 1000;
    function step(t) {
      if (t0 === null) { t0 = t; }
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = String(Math.round(end * e));
      if (p < 1) { requestAnimationFrame(step); } else { el.textContent = String(end); }
    }
    el.textContent = '0';
    requestAnimationFrame(step);
    setTimeout(function () { el.textContent = String(end); }, dur + 400);      // never leave a zero behind if the tab throttled the animation
  }
  var targets = $$('.bignums, [data-barchart], .split-bar, .diagram');
  if (targets.length && 'IntersectionObserver' in window && !reduce) {
    root.classList.add('js');
    $$('.barrow').forEach(function (r, i) { r.style.setProperty('--k', i % 12); });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) { return; }
        e.target.classList.add('is-in');
        $$('[data-count]', e.target).forEach(countUp);
        io.unobserve(e.target);
      });
    }, { threshold: 0.25 });
    targets.forEach(function (t) { io.observe(t); });
  }

  /* ---- explorer ---- */
  var xp = $('[data-explorer]');
  if (xp) {
    var q = $('[data-xp-q]', xp), status = $('[data-xp-status]', xp), allBtn = $('[data-xp-all]', xp), empty = $('[data-xp-empty]', xp);
    var mods = $$('[data-mod]', xp), kind = '', expanded = false;
    var total = $$('.feat__row', xp).length;
    var plain = {};                                             // original text of each name, so highlights can be removed
    allBtn.hidden = false;

    function openFor(id) {
      var d = id && document.getElementById(id);
      if (d && d.tagName === 'DETAILS') { d.open = true; }
    }
    function apply() {
      var term = q.value.trim().toLowerCase(), shown = 0, any = false;
      mods.forEach(function (m) {
        var rows = $$('.feat__row', m), n = 0;
        rows.forEach(function (r) {
          var ok = (!kind || r.getAttribute('data-kind') === kind) && (!term || r.getAttribute('data-text').indexOf(term) !== -1);
          r.hidden = !ok;
          if (ok) { n++; }
        });
        m.hidden = n === 0;
        if (n) { any = true; }
        if (term || kind) { m.open = n > 0 ? true : m.open; }
        $('[data-mod-n]', m).textContent = String(n);
        var link = $('[data-xp-n="' + m.id + '"]', xp);
        if (link) { link.textContent = String(n); link.parentNode.classList.toggle('is-empty', n === 0); }
        shown += n;
      });
      empty.hidden = any;
      status.textContent = (term || kind) ? ('Showing ' + shown + ' of ' + total + ' features.') : ('Showing all ' + total + ' features.');
    }
    q.addEventListener('input', apply);
    $$('[data-xp-kind]', xp).forEach(function (b) {
      b.addEventListener('click', function () {
        kind = b.getAttribute('data-xp-kind');
        $$('[data-xp-kind]', xp).forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
        apply();
      });
    });
    allBtn.addEventListener('click', function () {
      expanded = !expanded;
      mods.forEach(function (m) { if (!m.hidden) { m.open = expanded; } });
      allBtn.textContent = expanded ? 'Collapse all' : 'Expand all';
    });
    $$('[data-xp-link], [data-open]').forEach(function (a) {
      a.addEventListener('click', function () { openFor(a.getAttribute('data-xp-link') || a.getAttribute('data-open')); });
    });
    if (location.hash) { openFor(location.hash.slice(1)); }
    window.addEventListener('hashchange', function () { openFor(location.hash.slice(1)); });

    // module in view -> mark it in the index
    if ('IntersectionObserver' in window) {
      var vis = {};
      var so = new IntersectionObserver(function (es) {
        es.forEach(function (e) { vis[e.target.id] = e.isIntersecting; });
        var first = mods.filter(function (m) { return vis[m.id] && !m.hidden; })[0];
        $$('[data-xp-link]', xp).forEach(function (a) { a.setAttribute('aria-current', first && a.getAttribute('data-xp-link') === first.id ? 'true' : 'false'); });
      }, { rootMargin: '-120px 0px -55% 0px' });
      mods.forEach(function (m) { so.observe(m); });
    }
  }

  /* ---- tabs ---- */
  $$('[data-tabs]').forEach(function (box) {
    var tabs = $$('[role=tab]', box), panels = $$('[data-panel]', box);
    box.classList.add('js-tabs');
    function show(name, focus) {
      tabs.forEach(function (t) {
        var on = t.getAttribute('data-tab') === name;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        if (on && focus) { t.focus(); }
      });
      panels.forEach(function (p) { p.hidden = p.getAttribute('data-panel') !== name; });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { show(t.getAttribute('data-tab')); });
      t.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : null;
        if (n === null) { return; }
        e.preventDefault();
        show(tabs[(n + tabs.length) % tabs.length].getAttribute('data-tab'), true);
      });
    });
    show('alerts');
  });

  /* ---- in-page bar: current section ---- */
  var nav = $('[data-tiernav]');
  if (nav && 'IntersectionObserver' in window) {
    var links = $$('.tiernav__links a', nav);
    var secs = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); }).filter(Boolean);
    var seen = {};
    var no = new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen[e.target.id] = e.isIntersecting; });
      var cur = secs.filter(function (s) { return seen[s.id]; })[0];
      links.forEach(function (a) { a.setAttribute('aria-current', cur && a.getAttribute('href') === '#' + cur.id ? 'true' : 'false'); });
    }, { rootMargin: '-140px 0px -60% 0px' });
    secs.forEach(function (s) { no.observe(s); });
  }
})();
