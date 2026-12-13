/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/hero.js
 * DOES: Runs the home hero's Connect button: before -> after on press, and back again with "See it before".
 * HOLDS: The state classes on .hero (is-before, is-after, is-back); the statement's run class (restarted by remove, reflow, add); a polite screen-reader message at the start and end
 *       (never a counter); and the funnel events `weam:connect-click` (every press of Connect) and `weam:hero-complete` (once, when the first run ends). The sequence itself is CSS
 *       (hero.css). With reduced motion the state changes at once. The button uses aria-disabled while busy so keyboard focus is never lost.
 */
(function () {
  'use strict';
  var hero = document.querySelector('[data-weam-hero]');
  if (!hero) return;
  var btn = hero.querySelector('[data-hero-connect]');
  var label = hero.querySelector('[data-hero-label]');
  var stmt = hero.querySelector('[data-hero-console]');
  var announce = hero.querySelector('[data-hero-announce]');
  if (!btn || !label || !stmt) return;
  var RUN_MS = 4900;                       // the press to the end of the statement's last step in hero.css (1.5 s lens + 2.9 s for the statement + the flag's half second)
  var BACK_MS = 1500;                      // the way home
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var state = 'before', busy = false, completed = false;
  var seen = true, shown = !document.hidden;                          // the logos drift only while the hero is on screen and the tab is in front
  function pause() { hero.classList.toggle('is-paused', !(seen && shown)); }
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { seen = e[0].isIntersecting; pause(); }).observe(hero);
  document.addEventListener('visibilitychange', function () { shown = !document.hidden; pause(); });

  function say(msg) { if (announce) announce.textContent = msg; }
  function ready(text) { busy = false; btn.classList.remove('is-busy'); btn.removeAttribute('aria-disabled'); label.textContent = text; }

  function connect() {
    busy = true; state = 'after';
    btn.classList.add('is-busy'); btn.setAttribute('aria-disabled', 'true');
    label.textContent = 'Connecting...';
    say('Connecting your tools.');
    document.dispatchEvent(new CustomEvent('weam:connect-click'));
    hero.classList.remove('is-before', 'is-back');
    hero.classList.add('is-after');
    stmt.classList.remove('is-run');
    void stmt.offsetWidth;                 // restart the CSS animations
    stmt.classList.add('is-run');
    setTimeout(function () {
      ready('See it before');
      say(stmt.getAttribute('data-summary') || 'The tools are connected.');
      if (!completed) { completed = true; document.dispatchEvent(new CustomEvent('weam:hero-complete')); }
    }, reduce ? 0 : RUN_MS);
  }

  function back() {
    busy = true; state = 'before';
    btn.classList.add('is-busy'); btn.setAttribute('aria-disabled', 'true');
    say('Back to the before.');
    hero.classList.remove('is-after');
    hero.classList.add('is-before', 'is-back');
    stmt.classList.remove('is-run');
    setTimeout(function () { hero.classList.remove('is-back'); ready('Connect your tools'); }, reduce ? 0 : BACK_MS);
  }

  btn.addEventListener('click', function () {
    if (busy) return;
    if (state === 'before') connect(); else back();
  });
})();
