/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/theme.js
 * DOES: Small visual touches shared by every page: a hairline under the sticky header once the page scrolls, a slide-up reveal for
 *       elements marked data-rise, and the footer chart drawing itself when it comes into view.
 * HOLDS: No tracking, no storage, no network. Everything has a finished static state, so the page is complete without this file
 *       and for visitors who ask for reduced motion.
 */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var header = document.querySelector('.site-header');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  if (reduce || !('IntersectionObserver' in window)) return;

  var risers = document.querySelectorAll('[data-rise]');
  if (risers.length) {
    root.classList.add('js');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    risers.forEach(function (el) { io.observe(el); });
  }

  var ledger = document.querySelector('[data-ledger]');
  if (ledger) {
    ledger.classList.add('is-armed');
    var lo = new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting) { ledger.classList.add('is-visible'); lo.disconnect(); }
    }, { threshold: 0.4 });
    lo.observe(ledger);
  }
})();
