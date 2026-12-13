/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/physics.js
 * DOES: Gives the page weight and momentum, so it answers a hand instead of sitting still: buttons lean toward the pointer, the logos in the hero can be picked up and thrown (they glide, bounce off the edges and swing back home on a spring),
 *       plan cards and monitor panels tilt toward the pointer, and a few headline blocks trail the scroll a little when it is fast, then settle.
 * HOLDS: One damped-spring solver (mass on a spring, stepped in small slices so it stays stable) and one shared requestAnimationFrame loop that runs only while something is still moving and stops by itself when everything is at rest.
 *       Magnetic buttons (.btn and .connect, pointer only, move by the individual translate property), draggable hero logos (only before Connect is pressed, mouse or pen only; the offset is written as the custom properties --dx and --dy,
 *       which hero.css adds to the logo's position), pointer tilt for [data-tilt] elements, and scroll lean for [data-lag] elements (translate and rotate). Nothing here runs with prefers-reduced-motion, and it stops cleanly if the
 *       setting is switched on while the page is open. No library, no inline style attribute (only CSSOM), no network request, nothing stored.
 */
(function () {
  'use strict';
  if (!window.matchMedia || !window.requestAnimationFrame) return;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (calm.matches) return;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)');
  var off = false;

  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

  /* a mass on a spring: acceleration = -k (x - target) - c v. Steps in slices of at most 8 ms so a slow frame cannot blow it up. step() returns false once it is at rest. */
  function Spring(k, c) { this.k = k; this.c = c; this.x = 0; this.v = 0; this.t = 0; }
  Spring.prototype.step = function (dt) {
    var n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n, i;
    for (i = 0; i < n; i++) {
      this.v += (-this.k * (this.x - this.t) - this.c * this.v) * h;
      this.x += this.v * h;
    }
    if (Math.abs(this.v) < 0.12 && Math.abs(this.x - this.t) < 0.06) { this.x = this.t; this.v = 0; return false; }
    return true;
  };

  /* the one loop: every body has step(dt) and says whether it is still moving */
  var bodies = [], raf = 0, last = 0;
  function loop(now) {
    var dt = last ? Math.min(0.034, (now - last) / 1000) : 0.016, i;
    last = now;
    for (i = bodies.length - 1; i >= 0; i--) if (!bodies[i].step(dt)) bodies.splice(i, 1);
    raf = bodies.length && !off ? window.requestAnimationFrame(loop) : 0;
    if (!raf) last = 0;
  }
  function add(b) {
    if (off) return;
    if (bodies.indexOf(b) < 0) bodies.push(b);
    if (!raf) raf = window.requestAnimationFrame(loop);
  }

  var cleanups = [];

  /* ---- buttons lean toward the pointer when it is near, and spring back when it leaves ---- */
  function magnets() {
    if (!fine.matches) return;
    var items = Array.prototype.map.call(document.querySelectorAll('.btn, .connect'), function (el) {
      var b = { el: el, x: new Spring(190, 15), y: new Spring(190, 15), vis: false };
      b.step = function (dt) {
        var a = b.x.step(dt), c = b.y.step(dt);
        if (a || c) { el.style.translate = b.x.x.toFixed(2) + 'px ' + b.y.x.toFixed(2) + 'px'; return true; }
        el.style.removeProperty('translate');
        return false;
      };
      return b;
    });
    if (!items.length) return;
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { items.forEach(function (b) { if (b.el === e.target) b.vis = e.isIntersecting; }); });
      });
      items.forEach(function (b) { io.observe(b.el); });
    } else { items.forEach(function (b) { b.vis = true; }); }
    var px = 0, py = 0, pending = false;
    function aim() {
      pending = false;
      items.forEach(function (b) {
        if (!b.vis || b.el.disabled) return;
        var r = b.el.getBoundingClientRect();
        var cx = r.left + r.width / 2 - b.x.x, cy = r.top + r.height / 2 - b.y.x;       // the resting centre, without the lean it already has
        var dx = px - cx, dy = py - cy;
        var near = Math.abs(dx) < r.width / 2 + 56 && Math.abs(dy) < r.height / 2 + 56;
        var tx = near ? clamp(dx * 0.28, -11, 11) : 0, ty = near ? clamp(dy * 0.34, -9, 9) : 0;
        if (tx !== b.x.t || ty !== b.y.t) { b.x.t = tx; b.y.t = ty; add(b); }
      });
    }
    function onMove(e) {
      if (off || e.pointerType === 'touch') return;
      px = e.clientX; py = e.clientY;
      if (!pending) { pending = true; window.requestAnimationFrame(aim); }
    }
    function release() { items.forEach(function (b) { if (b.x.t || b.y.t) { b.x.t = 0; b.y.t = 0; add(b); } }); }
    document.addEventListener('pointermove', onMove, { passive: true });
    document.documentElement.addEventListener('pointerleave', release);
    window.addEventListener('blur', release);
    cleanups.push(function () { items.forEach(function (b) { b.el.style.removeProperty('translate'); }); });
  }

  /* ---- plan cards and monitor panels tilt toward the pointer ---- */
  function tilts() {
    if (!fine.matches) return;
    var els = Array.prototype.slice.call(document.querySelectorAll('[data-tilt]'));
    els.forEach(function (el) {
      var b = { rx: new Spring(150, 16), ry: new Spring(150, 16) };
      b.step = function (dt) {
        var a = b.rx.step(dt), c = b.ry.step(dt);
        if (a || c) { el.style.transform = 'perspective(1100px) rotateX(' + b.rx.x.toFixed(2) + 'deg) rotateY(' + b.ry.x.toFixed(2) + 'deg)'; return true; }
        el.style.removeProperty('transform');
        el.style.removeProperty('will-change');
        return false;
      };
      el.addEventListener('pointermove', function (e) {
        if (off || e.pointerType === 'touch') return;
        var r = el.getBoundingClientRect();
        b.ry.t = clamp((e.clientX - r.left) / r.width * 2 - 1, -1, 1) * 4.5;
        b.rx.t = -clamp((e.clientY - r.top) / r.height * 2 - 1, -1, 1) * 3.5;
        el.style.willChange = 'transform';
        add(b);
      });
      el.addEventListener('pointerleave', function () { b.rx.t = 0; b.ry.t = 0; add(b); });
      cleanups.push(function () { el.style.removeProperty('transform'); el.style.removeProperty('will-change'); });
    });
  }

  /* ---- a few blocks trail a fast scroll and settle after it: the lag is the spring catching up ---- */
  function lags() {
    var els = Array.prototype.slice.call(document.querySelectorAll('[data-lag]'));
    if (!els.length) return;
    var items = els.map(function (el, i) {
      var b = { y: new Spring(110, 12), r: new Spring(110, 12), s: i % 2 ? 1 : -1 };
      b.apply = function () {
        if (b.y.x === 0 && b.r.x === 0) { el.style.removeProperty('translate'); el.style.removeProperty('rotate'); return; }
        el.style.translate = '0 ' + b.y.x.toFixed(2) + 'px';
        el.style.rotate = b.r.x.toFixed(3) + 'deg';
      };
      return b;
    });
    var seen = window.pageYOffset, lastY = seen, vs = 0, running = false;
    var feed = {
      step: function (dt) {
        var y = window.pageYOffset, v = (y - lastY) / dt, moving = false;
        lastY = y;
        vs += (v - vs) * 0.3;                                                              // pixels per second, smoothed
        var ty = clamp(vs * 0.006, -12, 12), tr = clamp(vs * 0.00028, -0.7, 0.7);
        items.forEach(function (b) {
          b.y.t = ty; b.r.t = tr * b.s;
          var m1 = b.y.step(dt), m2 = b.r.step(dt);
          b.apply();
          if (m1 || m2) moving = true;
        });
        if (!moving && Math.abs(vs) < 1) { running = false; return false; }
        return true;
      }
    };
    window.addEventListener('scroll', function () {
      if (off) return;
      var y = window.pageYOffset;
      if (!running) { running = true; lastY = seen; }
      seen = y;
      add(feed);
    }, { passive: true });
    cleanups.push(function () { els.forEach(function (el) { el.style.removeProperty('translate'); el.style.removeProperty('rotate'); }); });
  }

  /* ---- the hero logos: pick one up, throw it, watch it glide, bounce and swing home. Only before Connect is pressed. ---- */
  function logos() {
    var hero = document.querySelector('.hero');
    if (!hero || !fine.matches) return;
    var live = function () { return hero.classList.contains('is-before') && !hero.classList.contains('is-back'); };
    var all = Array.prototype.map.call(hero.querySelectorAll('.tool'), function (el) {
      var img = el.querySelector('img');
      if (img) img.draggable = false;
      var b = { el: el, x: new Spring(30, 7), y: new Spring(30, 7), drag: false, lo: [0, 0], hi: [0, 0], pts: [], sx: 0, sy: 0, ox: 0, oy: 0, id: -1 };
      function write() {
        el.style.setProperty('--dx', b.x.x.toFixed(1) + 'px');
        el.style.setProperty('--dy', b.y.x.toFixed(1) + 'px');
      }
      b.write = write;
      b.step = function (dt) {
        if (b.drag) return true;
        var a = b.x.step(dt), c = b.y.step(dt);
        if (b.x.x < b.lo[0]) { b.x.x = b.lo[0]; b.x.v = Math.abs(b.x.v) * 0.5; }           // the stage edges are walls
        if (b.x.x > b.hi[0]) { b.x.x = b.hi[0]; b.x.v = -Math.abs(b.x.v) * 0.5; }
        if (b.y.x < b.lo[1]) { b.y.x = b.lo[1]; b.y.v = Math.abs(b.y.v) * 0.5; }
        if (b.y.x > b.hi[1]) { b.y.x = b.hi[1]; b.y.v = -Math.abs(b.y.v) * 0.5; }
        write();
        if (a || c) return true;
        el.style.removeProperty('--dx');
        el.style.removeProperty('--dy');
        return false;
      };
      function soft(v, lo, hi) { return v < lo ? lo + (v - lo) * 0.25 : v > hi ? hi + (v - hi) * 0.25 : v; }
      el.addEventListener('pointerdown', function (e) {
        if (off || !live() || e.pointerType === 'touch' || e.button !== 0) return;
        var r = el.getBoundingClientRect(), box = (el.offsetParent || hero).getBoundingClientRect();
        var homeL = r.left - b.x.x, homeT = r.top - b.y.x;
        b.lo = [box.left - homeL + 4, box.top - homeT + 4];
        b.hi = [box.right - (homeL + r.width) - 4, box.bottom - (homeT + r.height) - 4];
        b.drag = true; b.id = e.pointerId; b.sx = e.clientX; b.sy = e.clientY; b.ox = b.x.x; b.oy = b.y.x;
        b.x.v = 0; b.y.v = 0; b.pts = [{ t: e.timeStamp, x: e.clientX, y: e.clientY }];
        el.classList.add('is-grabbed');
        try { el.setPointerCapture(e.pointerId); } catch (err) { /* the pointer is gone already */ }
        add(b);
        e.preventDefault();
      });
      el.addEventListener('pointermove', function (e) {
        if (!b.drag || e.pointerId !== b.id) return;
        b.x.x = soft(b.ox + e.clientX - b.sx, b.lo[0], b.hi[0]);
        b.y.x = soft(b.oy + e.clientY - b.sy, b.lo[1], b.hi[1]);
        b.pts.push({ t: e.timeStamp, x: e.clientX, y: e.clientY });
        if (b.pts.length > 8) b.pts.shift();
        write();
      });
      function drop(e) {
        if (!b.drag || e.pointerId !== b.id) return;
        b.drag = false;
        el.classList.remove('is-grabbed');
        var p = b.pts, a = p[0], z = p[p.length - 1], span = z.t - a.t;
        if (span > 8 && e.timeStamp - z.t < 70) {                                             // still moving as it was let go: that is a throw
          b.x.v = clamp((z.x - a.x) / span * 1000, -2400, 2400);
          b.y.v = clamp((z.y - a.y) / span * 1000, -2400, 2400);
        }
        b.x.t = 0; b.y.t = 0;
        add(b);
      }
      el.addEventListener('pointerup', drop);
      el.addEventListener('pointercancel', drop);
      return b;
    });
    /* Connect pressed: every logo is sent home fast (before they shake and fly to the middle), and picked-up ones are let go */
    function sync() {
      all.forEach(function (b) {
        var stiff = !live();
        b.x.k = b.y.k = stiff ? 260 : 30;
        b.x.c = b.y.c = stiff ? 26 : 7;
        if (stiff) { b.drag = false; b.el.classList.remove('is-grabbed'); b.x.t = 0; b.y.t = 0; add(b); }
      });
    }
    if ('MutationObserver' in window) new MutationObserver(sync).observe(hero, { attributes: true, attributeFilter: ['class'] });
    cleanups.push(function () { all.forEach(function (b) { b.el.style.removeProperty('--dx'); b.el.style.removeProperty('--dy'); b.el.classList.remove('is-grabbed'); }); });
  }

  /* if the visitor turns reduced motion on while the page is open, put everything back and stop */
  function stop() {
    off = true;
    bodies.length = 0;
    if (raf) window.cancelAnimationFrame(raf);
    raf = 0;
    cleanups.forEach(function (f) { f(); });
  }
  if (calm.addEventListener) calm.addEventListener('change', function () { if (calm.matches) stop(); });
  else if (calm.addListener) calm.addListener(function () { if (calm.matches) stop(); });

  magnets();
  tilts();
  lags();
  logos();
})();
