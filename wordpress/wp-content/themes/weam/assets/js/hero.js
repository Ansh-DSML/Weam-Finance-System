/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/hero.js
 * DOES: Runs the Hero v2 sequence once per page load: shake, merge, screen light-up with dollar
 *       shower, pills, CTAs.
 * HOLDS: Stage state machine (classes a..e), responsive scale (--k) and rain height (--fall).
 *       There is deliberately no replay: a browser refresh resets it.
 */
(function () {
  'use strict';
  var hero = document.querySelector('[data-weam-hero]');
  if (!hero) return;
  var stage = hero.querySelector('[data-hero-stage]');
  var goBtn = hero.querySelector('[data-hero-go]');
  var label = hero.querySelector('[data-hero-label]');
  var count = hero.querySelector('[data-hero-count]');
  var connectRow = hero.querySelector('[data-hero-connect]');
  var ctaRow = hero.querySelector('[data-hero-ctas]');
  var TOTAL = parseInt(hero.getAttribute('data-total') || '24', 10);
  var started = false, tick = null, timers = [];

  function fit() {
    var w = hero.clientWidth;
    var k = w >= 1440 ? 1 : (w >= 720 ? w / 1440 : w / 700);
    stage.style.setProperty('--k', Math.min(1, k).toFixed(4));
    hero.style.setProperty('--fall', (hero.offsetHeight + 140) + 'px');
  }
  var rz;
  window.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(fit, 80); });
  fit();
  if (window.ResizeObserver) { new ResizeObserver(fit).observe(hero); }

  function setStage(n) {
    ['b', 'c', 'd', 'e'].forEach(function (c, i) { hero.classList.toggle(c, i < n); });
  }
  function at(ms, fn) { timers.push(setTimeout(fn, ms)); }

  goBtn.addEventListener('click', function () {
    if (started) return;           // one run per page load, by design
    started = true;
    goBtn.disabled = true;
    label.textContent = 'Connecting...';
    var n = 0;
    setStage(1);
    at(900, function () {
      setStage(2);
      tick = setInterval(function () { n = Math.min(TOTAL, n + 1); count.textContent = n; }, 38);
    });
    at(1800, function () {
      clearInterval(tick); n = TOTAL; count.textContent = n;
      label.textContent = 'Connected';
      setStage(3);
    });
    at(2700, function () {
      setStage(4);
      connectRow.hidden = true;
      ctaRow.hidden = false;
      document.dispatchEvent(new CustomEvent('weam:hero-complete'));
    });
  });
})();
