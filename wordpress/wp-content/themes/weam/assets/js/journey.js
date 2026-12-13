/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/journey.js
 * DOES: Plays the pilot journey once when the section is first seen: a marker leaves the first stop, follows a winding road through all four, and changes shape at each one (a link, a clock running back, three lines becoming one, a finished report), lighting each stop as it arrives.
 * HOLDS: The road (drawn from the measured centres of the four stop circles, so it works whether the stops stand in a row or stack in a column, and redraws on resize); a small timeline in requestAnimationFrame (travel, a short stop, travel...) that eases
 *       in and out of every stop and leans the marker a little into its speed; a "play again" button shown after the first run. Without script all four stops are simply shown lit. With reduced motion the journey is shown finished and nothing moves.
 *       No inline style attribute (only CSSOM), no library, no network request. It stops its own frame loop when the journey ends.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-route]');
  if (!root || !window.requestAnimationFrame) return;
  var road = root.querySelector('.route__road');
  var done = root.querySelector('.route__done');
  var stops = Array.prototype.slice.call(root.querySelectorAll('[data-stop]'));
  var rider = root.querySelector('[data-rider]');
  var core = rider && rider.querySelector('.route__core');
  var replay = root.querySelector('[data-replay]');
  var n = stops.length;
  if (!road || !done || !rider || !core || n < 2) return;
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');

  var TRAVEL = 1150, HOLD = 600, LEAD = 500;       // milliseconds: one leg, one stop, the wait before leaving the first stop
  var marks = [], total = 0, half = 38;            // road length at each stop, whole length, half the marker's width
  var pos = 0, lean = 0, frame = 0, started = false, finished = false, litNow = -1;

  function centre(el, base) {
    var r = el.getBoundingClientRect();
    return { x: r.left + r.width / 2 - base.left, y: r.top + r.height / 2 - base.top };
  }

  /* an S bend between each pair of stops, bending the other way each time, so the road winds */
  function build() {
    var base = root.getBoundingClientRect();
    var pts = stops.map(function (s) { return centre(s.querySelector('.route__node'), base); });
    var vertical = Math.abs(pts[n - 1].y - pts[0].y) > Math.abs(pts[n - 1].x - pts[0].x);
    half = rider.offsetWidth / 2 || 38;
    var d = 'M' + pts[0].x.toFixed(1) + ' ' + pts[0].y.toFixed(1), i, p, q, amp, c1, c2;
    marks = [0];
    for (i = 1; i < n; i++) {
      p = pts[i - 1]; q = pts[i];
      amp = (vertical ? 22 : 30) * (i % 2 ? 1 : -1);
      c1 = vertical ? { x: p.x + amp, y: p.y + (q.y - p.y) * 0.5 } : { x: p.x + (q.x - p.x) * 0.5, y: p.y - amp };
      c2 = vertical ? { x: q.x - amp, y: q.y - (q.y - p.y) * 0.5 } : { x: q.x - (q.x - p.x) * 0.5, y: q.y + amp };
      d += ' C' + c1.x.toFixed(1) + ' ' + c1.y.toFixed(1) + ' ' + c2.x.toFixed(1) + ' ' + c2.y.toFixed(1) + ' ' + q.x.toFixed(1) + ' ' + q.y.toFixed(1);
      done.setAttribute('d', d);
      marks.push(done.getTotalLength());
    }
    total = marks[n - 1];
    road.setAttribute('d', d);
    done.style.strokeDasharray = total + ' ' + (total + 2);
  }

  function place(len, tilt) {
    var pt = done.getPointAtLength(Math.max(0, Math.min(total, len)));
    rider.style.transform = 'translate3d(' + (pt.x - half).toFixed(1) + 'px,' + (pt.y - half).toFixed(1) + 'px,0)';
    core.style.transform = 'rotate(' + tilt.toFixed(2) + 'deg) scale(' + (1 + Math.min(0.07, Math.abs(tilt) * 0.007)).toFixed(3) + ',' + (1 - Math.min(0.04, Math.abs(tilt) * 0.004)).toFixed(3) + ')';
    done.style.strokeDashoffset = String(total - Math.max(0, Math.min(total, len)));
    pos = len;
  }

  function light(i) {
    if (i <= litNow) return;
    for (var k = litNow + 1; k <= i; k++) stops[k].classList.add('is-lit');
    litNow = i;
    rider.setAttribute('data-form', String(i + 1));
  }

  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

  function reset() {
    litNow = -1; lean = 0; finished = false;
    stops.forEach(function (s) { s.classList.remove('is-lit'); });
    rider.setAttribute('data-form', '1');
    place(0, 0);
    if (replay) replay.hidden = true;
  }

  function finishNow() {
    finished = true;
    light(n - 1);
    place(total, 0);
    root.classList.add('is-done');
    if (replay && !(calm && calm.matches)) replay.hidden = false;
  }

  function play() {
    window.cancelAnimationFrame(frame);
    reset();
    started = true;
    var t0 = 0, last = 0, lastX = 0, cycle = TRAVEL + HOLD, legs = n - 1;
    function step(now) {
      if (!t0) { t0 = now; last = now; }
      var t = now - t0 - LEAD, dt = Math.max(1, now - last), len, k, local, p;
      last = now;
      if (t < 0) { light(0); len = 0; }
      else {
        k = Math.floor(t / cycle);
        if (k >= legs) { finishNow(); return; }
        local = t - k * cycle;
        if (local < TRAVEL) { p = ease(local / TRAVEL); len = marks[k] + (marks[k + 1] - marks[k]) * p; }
        else { len = marks[k + 1]; light(k + 1); }
      }
      var before = done.getPointAtLength(pos).x, after = done.getPointAtLength(len).x;
      lastX = (after - before) / dt;                                        // sideways speed in pixels per millisecond
      lean += (Math.max(-12, Math.min(12, lastX * 22)) - lean) * 0.2;      // lean into the speed, settling when it stops
      place(len, lean);
      frame = window.requestAnimationFrame(step);
    }
    frame = window.requestAnimationFrame(step);
  }

  var timer = 0;
  function onResize() {
    window.clearTimeout(timer);
    timer = window.setTimeout(function () {
      var was = pos / (total || 1);
      build();
      place(finished || !started ? (finished ? total : 0) : was * total, 0);
    }, 120);
  }

  build();
  root.classList.add('is-live');
  reset();
  window.addEventListener('resize', onResize);
  if (replay) replay.addEventListener('click', play);

  if (calm && calm.matches) { finishNow(); return; }
  if (!('IntersectionObserver' in window)) { play(); return; }
  var io = new IntersectionObserver(function (entries) {
    if (entries.some(function (e) { return e.isIntersecting; })) { io.disconnect(); play(); }
  }, { threshold: 0.35, rootMargin: '0px 0px -10% 0px' });
  io.observe(root);
})();
