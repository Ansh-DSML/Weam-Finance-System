/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/hero.js
 * DOES: Runs the home hero's Connect button: before -> after on press, and back again with "See it before".
 * HOLDS: The state classes on .hero (is-before, is-after, is-back); the statement's run class (restarted by remove, reflow, add); a polite screen-reader message at the start and end
 *       (never a counter); the figures in the statement, which count up from zero as their row appears (the finished figure is already in the page, so no script means the finished table; "See it before" puts them
 *       back at once); and the funnel events `weam:connect-click` (every press of Connect) and `weam:hero-complete` (once, when the first run ends). The sequence itself is CSS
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

  /* ---- data that feels alive: each dollar figure in the statement counts up from zero when its row appears (the rows build from 2.4 s after the press, a quarter second apart, and the flag at 4.4 s, the same clock as hero.css).
          The finished text is in the page from the start and is put back whenever the run is cut short, so the table is never left half counted. Nothing here is announced to a screen reader. ---- */
  var figures = [], run = 0, COUNT_MS = 900;
  Array.prototype.forEach.call(stmt.querySelectorAll('.stmt__table tbody td:not(:last-child), .stmt__flag b, .stmt__flag span'), function (el) {
    var m = /^([^$]*\$)([\d,]+)([\s\S]*)$/.exec(el.textContent);
    if (!m) return;
    var tr = el.closest ? el.closest('tr') : null;
    var row = tr ? Array.prototype.indexOf.call(tr.parentNode.children, tr) : -1;
    figures.push({ el: el, pre: m[1], end: parseInt(m[2].replace(/,/g, ''), 10), post: m[3], at: row >= 0 ? 2400 + row * 250 : 4400, final: el.textContent });
  });
  function settle() { run++; figures.forEach(function (f) { f.el.textContent = f.final; }); }
  function countFigures() {
    if (reduce) return;
    var id = ++run;
    figures.forEach(function (f) {
      f.el.textContent = f.pre + '0' + f.post;
      setTimeout(function () {
        if (id !== run) return;
        var t0 = null;
        var frame = function (ts) {
          if (id !== run) return;
          if (t0 === null) t0 = ts;
          var p = Math.min(1, (ts - t0) / COUNT_MS), e = 1 - Math.pow(1 - p, 3);
          f.el.textContent = p < 1 ? f.pre + Math.round(f.end * e).toLocaleString('en-US') + f.post : f.final;
          if (p < 1) requestAnimationFrame(frame);
        };
        requestAnimationFrame(frame);
      }, f.at);
    });
  }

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
    countFigures();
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
    settle();
    setTimeout(function () { hero.classList.remove('is-back'); ready('Connect your tools'); }, reduce ? 0 : BACK_MS);
  }

  btn.addEventListener('click', function () {
    if (busy) return;
    if (state === 'before') connect(); else back();
  });
})();
