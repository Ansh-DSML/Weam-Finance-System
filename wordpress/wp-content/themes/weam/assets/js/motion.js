/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/motion.js
 * DOES: Small page enhancements that are all optional: reveal-on-scroll, count-up numbers, the back-to-top button and the FAQ group filter.
 * HOLDS: One IntersectionObserver for every [data-reveal] block (each reveals once; blocks already on screen are never hidden), a count-up for [data-count] numbers (the final text is already in the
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
