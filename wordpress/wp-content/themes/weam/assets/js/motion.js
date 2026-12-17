/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/motion.js
 * DOES: Small page enhancements that are all optional: reveal-on-scroll, the staged entrance of every section (headline first and slowest, then the sentence under it, then the blocks one by one), count-up numbers, the back-to-top button and the FAQ group filter.
 * HOLDS: One IntersectionObserver for every [data-reveal] block (each reveals once; blocks already on screen are never hidden), a second one for the staged entrance (every h2 and every block of a section that is still below the fold gets st-wait,
 *       and is-in when it comes into view; the pieces that arrive together are numbered in document order, and a heading in the batch makes the others hold a beat; scenes, the journey and the deck keep their own motion), a count-up for [data-count] numbers (the final text is already in the
 *       page), the show/hide and smooth scroll of [data-to-top] (a plain #top link without script), and the FAQ chips. With reduced motion nothing is hidden and nothing moves.
 *       Without this file every block is visible and every control still works. No inline script, no library, no network request.
 */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  function countUp(host) {
    var els = host.matches('[data-count]') ? [host] : Array.prototype.slice.call(host.querySelectorAll('[data-count]'));
    els.forEach(function (el) {
      var m = /^(\D*)([\d,]+)(.*)$/.exec(el.textContent.trim());
      if (!m || el.getAttribute('data-counted')) return;
      el.setAttribute('data-counted', '1');
      var end = parseInt(m[2].replace(/,/g, ''), 10), t0 = null, dur = 900;
      function frame(ts) {
        if (t0 === null) t0 = ts;
        var p = Math.min(1, (ts - t0) / dur), e = 1 - Math.pow(1 - p, 3);
        el.textContent = m[1] + Math.round(end * e).toLocaleString('en-US') + m[3];
        if (p < 1) requestAnimationFrame(frame);
      }
      el.textContent = m[1] + '0' + m[3];
      requestAnimationFrame(frame);
    });
  }

  var items = Array.prototype.slice.call(document.querySelectorAll('[data-reveal]'));
  function show(el) { el.classList.add('is-in'); countUp(el); }
  if (!reduce && 'IntersectionObserver' in window && items.length) {
    var vh = window.innerHeight || 800;
    var later = items.filter(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top < vh * 0.9 && r.bottom > 0) { el.classList.add('is-in'); return false; }      // already on screen: it is never hidden, so nothing flashes
      return true;
    });
    root.classList.add('motion-ready');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.01 });
    later.forEach(function (el) { io.observe(el); });
    window.addEventListener('beforeprint', function () { items.forEach(function (el) { el.classList.add('is-in'); }); });
  }

  /* ---- the staged entrance: the headline first and slowest, the sentence under it a beat later, then the blocks one after another ---- */
  (function () {
    if (reduce || !('IntersectionObserver' in window)) return;
    var OWN = '[data-reveal], [data-scene], [data-route], .deck, .scene__tag';                  // these play their own motion, or none
    var LEAF = '.ledger > li, .step, .card, .cs, .stat, .path, .wall__item, .checks > li, details, .gets > li, .sec__head > p, .answer';
    var found = [];
    try {
      Array.prototype.forEach.call(document.querySelectorAll('main .sec:not(.deck)'), function (sec) {
        var heads = Array.prototype.filter.call(sec.querySelectorAll('h2'), function (h) { return !h.closest(OWN + ', details, .path, .dcard, .stmt, .calc__out'); });
        var cands = Array.prototype.filter.call(sec.querySelectorAll('.wrap > *, ' + LEAF), function (el) {
          return !el.matches('.sec__head, h1, h2, script, style, template, [hidden]') && !el.matches(OWN) && !el.parentElement.closest(OWN);
        });
        cands = cands.filter(function (a) { return !cands.some(function (b) { return b !== a && a.contains(b); }); });      // a block that holds other blocks is left alone: its pieces arrive instead
        heads.forEach(function (h) { h.classList.add('st-h'); found.push(h); });
        cands.forEach(function (c) { found.push(c); });
      });
      var vh = window.innerHeight || 800;
      var rects = found.map(function (el) { return el.getBoundingClientRect(); });                  // all the reads first, then all the writes: one layout, not one per block
      var waiting = found.filter(function (el, i) { return !(rects[i].bottom <= 0 || rects[i].top < vh * 0.92); });   // above the fold or already passed: never hidden
      if (!waiting.length) return;
      var seen = new IntersectionObserver(function (entries) {
        var batch = entries.filter(function (e) { return e.isIntersecting; }).map(function (e) { return e.target; });
        if (!batch.length) return;
        batch.sort(function (a, b) { return a.compareDocumentPosition(b) & 4 ? -1 : 1; });
        var head = batch.some(function (el) { return el.classList.contains('st-h'); });
        batch.forEach(function (el, i) {
          el.style.setProperty('--n', String(Math.min(i, 6)));
          el.style.setProperty('--hold', head && !el.classList.contains('st-h') ? '.4s' : '0s');
          el.classList.add('is-in');
          seen.unobserve(el);
        });
      }, { rootMargin: '0px 0px -10% 0px', threshold: 0 });
      waiting.forEach(function (el) { el.classList.add('st-wait'); seen.observe(el); });
      window.addEventListener('beforeprint', function () { waiting.forEach(function (el) { el.classList.add('is-in'); }); });
      root.classList.add('motion-ready');                                                            // last: the hidden start state only exists once everything above has worked
    } catch (err) {
      found.forEach(function (el) { el.classList.remove('st-wait'); });                              // whatever went wrong, nothing is left hidden
    }
  })();

  var top = document.querySelector('[data-to-top]');
  var sentinel = document.querySelector('[data-top-sentinel]');
  if (top && sentinel && 'IntersectionObserver' in window) {
    top.classList.add('is-hidden');                                 // at the top of the page there is nothing to go back to
    new IntersectionObserver(function (entries) { top.classList.toggle('is-hidden', entries[0].isIntersecting); }).observe(sentinel);
    top.addEventListener('click', function (ev) {
      ev.preventDefault();
      var brand = document.querySelector('.brand');
      if (brand) brand.focus({ preventScroll: true });              // keyboard users start again from the top, not from where the button was
      window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    });
  }

  var tools = document.querySelector('[data-faq-tools]');
  if (tools) {
    var groups = Array.prototype.slice.call(document.querySelectorAll('[data-faq-group]'));
    tools.hidden = false;
    tools.addEventListener('click', function (e) {
      var b = e.target.closest('[data-faq-filter]');
      if (!b) return;
      var key = b.getAttribute('data-faq-filter');
      Array.prototype.forEach.call(tools.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      groups.forEach(function (g) { g.hidden = !(key === 'all' || g.getAttribute('data-faq-group') === key); });
    });
  }
})();
