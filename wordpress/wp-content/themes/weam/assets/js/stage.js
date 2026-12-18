/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/stage.js
 * DOES: Plays the story of the picture beside the headline on the two plan pages, over and over while it is on screen: the desk window checks five locations, one shows a short deposit, a cursor travels to Approve and the
 *       gap clears (up to 100 locations); a beam sweeps forty location tiles, three gaps light up and each is handed to a named owner (over 100 locations).
 * HOLDS: One small player (a list of timed steps, a reset to the start frame, a finish that puts back the printed final frame, a pause when the picture is off screen or the tab is hidden, a hold of a few seconds on the
 *       final frame before the next run) and the two stories. The markup is printed in its final frame, so without this file, with reduced motion, or in the lite mode that frame is all there is. Changes between frames
 *       are classes only (stage.css makes them transitions); the counter and the bar use CSSOM custom properties. No inline style attribute, no library, no network request, nothing stored.
 */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (reduce || !('IntersectionObserver' in window)) return;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  function player(el, story) {
    var timers = [], visible = false, started = false, loop = 0;
    function clear() { timers.forEach(clearTimeout); timers = []; clearTimeout(loop); }
    function at(ms, fn) { timers.push(setTimeout(fn, ms)); }
    function snap(fn) {                                                         // change state with no transition, then let transitions run again
      el.classList.add('is-snap');
      fn();
      void el.offsetWidth;
      requestAnimationFrame(function () { el.classList.remove('is-snap'); });
    }
    function run() {
      clear();
      if (!visible || document.hidden || root.classList.contains('is-lite')) { snap(story.finish); return; }
      snap(story.reset);
      var end = story.play(at);
      at(end + 300, story.finish);                                              // the printed final frame, held for a while
      loop = setTimeout(run, end + 3600);
    }
    function update(v) {
      if (v === visible) return;
      visible = v;
      if (v) { if (started) run(); else { started = true; loop = setTimeout(run, 2000); } }   // the first run waits for the headline and the picture to arrive
      else { clear(); snap(story.finish); }
    }
    new IntersectionObserver(function (es) { update(es[0].isIntersecting); }, { threshold: 0.25 }).observe(el);
    document.addEventListener('visibilitychange', function () { if (document.hidden) { clear(); snap(story.finish); } else if (visible) { run(); } });
  }

  /* ---- up to 100 locations: the desk ---- */
  function desk(el) {
    var rows = el.querySelectorAll('.dsk__row'), btn = el.querySelector('.dsk__btn'), ctr = el.querySelector('.dsk__ctr'), prog = el.querySelector('.dsk__prog i');
    function count(n) { ctr.style.setProperty('--n', String(n)); prog.style.setProperty('--p', String(n / rows.length)); }
    function mark(row, state) { row.classList.remove('is-pend', 'is-chk', 'is-ok', 'is-bad'); if (state) row.classList.add(state); }
    function reset() {
      each(rows, function (r) { mark(r, 'is-pend'); });
      btn.classList.remove('is-ok', 'is-cur1', 'is-cur2', 'is-cur-out', 'is-press');
      count(0);
    }
    function finish() {
      each(rows, function (r) { mark(r, 'is-ok'); });
      btn.classList.remove('is-cur1', 'is-cur2', 'is-cur-out', 'is-press');
      btn.classList.add('is-ok');
      count(rows.length);
    }
    function play(at) {
      var ok = 0;
      each(rows, function (row, i) {
        var t = 400 + i * 700, bad = row.classList.contains('dsk__row--c');
        at(t, function () { mark(row, 'is-chk'); });
        at(t + 600, function () { mark(row, bad ? 'is-bad' : 'is-ok'); if (!bad) { ok++; count(ok); } });
      });
      at(4400, function () { btn.classList.add('is-cur1'); });                  // the cursor appears over the flagged row
      at(5200, function () { btn.classList.remove('is-cur1'); btn.classList.add('is-cur2'); });   // and glides to Approve
      at(6300, function () { btn.classList.add('is-press'); });
      at(6480, function () {
        btn.classList.remove('is-press');
        btn.classList.add('is-ok');
        mark(el.querySelector('.dsk__row--c'), 'is-ok');
        count(rows.length);
      });
      at(7000, function () { btn.classList.add('is-cur-out'); });             // the cursor fades where it is; finish() then puts it back out of sight
      return 7400;
    }
    return { reset: reset, play: play, finish: finish };
  }

  /* ---- over 100 locations: the grid ---- */
  function grid(el) {
    var field = el.querySelector('.gd__field'), tiles = el.querySelectorAll('.gt'), call = el.querySelector('.gd__call'), msgs = el.querySelectorAll('.gd__msg');
    var flagged = el.querySelectorAll('.gt--f'), COLS = 8, SWEEP = 2400;
    function reset() {
      field.classList.add('is-pre'); field.classList.remove('is-sweep');
      each(tiles, function (t) { t.classList.remove('is-on', 'is-own'); });
      call.classList.add('is-pre');
      each(msgs, function (m) { m.classList.remove('is-in'); });
      el.setAttribute('data-s', 'scan');
    }
    function finish() {
      field.classList.remove('is-pre', 'is-sweep');
      each(tiles, function (t) { t.classList.remove('is-on', 'is-own'); });
      call.classList.remove('is-pre');
      each(msgs, function (m) { m.classList.remove('is-in'); });
      el.removeAttribute('data-s');
    }
    function play(at) {
      at(500, function () { field.classList.add('is-sweep'); });
      for (var c = 0; c < COLS; c++) {
        (function (c) {
          at(500 + Math.round((c + 0.5) / COLS * SWEEP), function () {
            each(tiles, function (t, i) { if (i % COLS === c) t.classList.add('is-on'); });
          });
        })(c);
      }
      at(500 + SWEEP + 150, function () { el.setAttribute('data-s', 'gaps'); });
      each(flagged, function (tile, k) {
        at(3600 + k * 900, function () { tile.classList.add('is-own'); if (msgs[k]) msgs[k].classList.add('is-in'); });
      });
      at(3600 + flagged.length * 900, function () { el.setAttribute('data-s', 'own'); });
      return 3600 + flagged.length * 900 + 600;
    }
    return { reset: reset, play: play, finish: finish };
  }

  each(document.querySelectorAll('[data-stage]'), function (el) {
    var kind = el.getAttribute('data-stage');
    if (kind === 'desk') player(el, desk(el));
    else if (kind === 'grid') player(el, grid(el));
  });
})();
