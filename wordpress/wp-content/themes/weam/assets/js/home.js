/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/home.js
 * DOES: The home page's own motion, all of it optional: the hero's field of dots (it lights under the pointer, a pale wave crosses it now and then, and Connect sends one red ring through it), the marquee (moved every frame, faster
 *       while the visitor scrolls, backwards if they scroll up), the ring round the back-to-top button that fills as the page is read, and the two colour boxes that land when first seen.
 * HOLDS: One passive scroll handler (one animation frame at a time) that writes one number and nothing else: --p on the back-to-top button (how far down the page, 0 to 1, with is-complete at the very end). home.css reads
 *       it, so without this file the button is a plain disc. The marquee is a time-based loop (distance = speed x the time since the last frame, so a slow frame never makes it jump) that starts the moment the marquee is on
 *       screen and stops when it is not. The dot field is a canvas of about a thousand dots on a 34 px grid, drawn only while the hero is on screen and the tab is in front; with reduced motion, or in the lite mode (glass.js
 *       adds is-lite to <html> when the page cannot hold 24 frames a second), it is drawn once and never moves. Colours are read from the page's own tokens (--ft-red, --ft-blue). No library, no network request, no inline script.
 */
(function () {
  'use strict';
  if (!document.body.classList.contains('home')) return;
  var win = window, doc = document, root = doc.documentElement;
  var reduce = !!(win.matchMedia && win.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var raf = win.requestAnimationFrame.bind(win);
  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

  /* ---- the back-to-top button: the share of the page that has been read ---- */
  var top = doc.querySelector('[data-to-top]');
  var ticking = false;
  function readShare() {
    ticking = false;
    if (!top) return;
    var max = root.scrollHeight - (win.innerHeight || 800);
    var p = max > 0 ? clamp((win.pageYOffset || root.scrollTop || 0) / max, 0, 1) : 0;
    top.style.setProperty('--p', p.toFixed(4));
    top.classList.toggle('is-complete', p > 0.985);
  }
  function askShare() { if (!ticking) { ticking = true; raf(readShare); } }
  win.addEventListener('scroll', askShare, { passive: true });
  win.addEventListener('resize', askShare);
  readShare();

  /* ---- the colour boxes land when first seen (a scale, once) ---- */
  var slabs = Array.prototype.slice.call(doc.querySelectorAll('[data-slab]'));
  if (slabs.length && 'IntersectionObserver' in win && !reduce) {
    var landed = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); landed.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    slabs.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top < (win.innerHeight || 800) * 0.9 && r.bottom > 0) { el.classList.add('is-in'); return; }      // already on screen: never held back
      el.classList.add('slab-wait');
      landed.observe(el);
    });
  }

  /* ---- the marquee: two rows, one each way. Speed = a steady base + the scroll speed (signed: scrolling up slows a row and then turns it round). ---- */
  var marquee = doc.querySelector('[data-marquee]');
  if (marquee && !reduce && 'IntersectionObserver' in win) {
    var rows = Array.prototype.map.call(marquee.querySelectorAll('.marquee__track'), function (el, i) { return { el: el, x: 0, half: 0, dir: i % 2 ? 1 : -1 }; });
    var BASE = 84, last = 0, lastY = win.pageYOffset || 0, vel = 0, seen = false, going = false;
    var measure = function () { rows.forEach(function (r) { r.half = r.el.scrollWidth / 2; }); };
    measure();
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(measure);                // the serif arrives after first paint and changes the widths
    win.addEventListener('resize', measure);
    var step = function (ts) {
      if (!seen) { going = false; return; }
      var dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60;
      last = ts;
      var y = win.pageYOffset || 0;
      vel += ((y - lastY) / dt - vel) * 0.12;                                       // scroll speed in px/s, smoothed
      lastY = y;
      var go = BASE + clamp(vel * 0.28, -1700, 1700);
      rows.forEach(function (r) {
        r.x += r.dir * go * dt;
        if (r.half > 0) { while (r.x <= -r.half) r.x += r.half; while (r.x > 0) r.x -= r.half; }
        r.el.style.transform = 'translate3d(' + r.x.toFixed(2) + 'px,0,0)';
      });
      raf(step);
    };
    new IntersectionObserver(function (e) {
      seen = e[0].isIntersecting;
      if (seen && !going) { going = true; last = 0; lastY = win.pageYOffset || 0; raf(step); }
    }, { rootMargin: '120px 0px' }).observe(marquee);
  }

  /* ---- the hero's field of dots ---- */
  var hero = doc.querySelector('[data-weam-hero]');
  var cv = hero && hero.querySelector('[data-field]');
  var ctx = cv && cv.getContext && cv.getContext('2d');
  if (ctx) {
    var tone = function (name, fallback) {
      var m = /^#([0-9a-f]{6})$/i.exec(win.getComputedStyle(doc.body).getPropertyValue(name).trim());
      return m ? [parseInt(m[1].slice(0, 2), 16), parseInt(m[1].slice(2, 4), 16), parseInt(m[1].slice(4, 6), 16)] : fallback;
    };
    var RED = tone('--ft-red', [240, 64, 42]), BLUE = tone('--ft-blue', [150, 172, 214]);
    var SP = 34, W = 0, H = 0, still = reduce || root.classList.contains('is-lite');
    var ptr = { x: -9999, y: -9999, tx: -9999, ty: -9999, on: false, k: 0 }, shock = null, visible = false, drawing = false;
    var fit = function () {
      var r = hero.getBoundingClientRect(), dpr = Math.min(2, win.devicePixelRatio || 1);
      W = Math.max(1, Math.round(r.width)); H = Math.max(1, Math.round(r.height));
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (still) paint(0, true);
    };
    var paint = function (now, calm) {
      ctx.clearRect(0, 0, W, H);
      if (!calm) { ptr.x += (ptr.tx - ptr.x) * 0.2; ptr.y += (ptr.ty - ptr.y) * 0.2; ptr.k += ((ptr.on ? 1 : 0) - ptr.k) * 0.08; }
      var t = now / 1000, centre = -0.3 + ((t % 13) / 13) * 1.6;                      // the pale wave: one diagonal pass about every 13 seconds
      var rad = -1;
      if (shock) { rad = (now - shock.t0) * 0.9; if (rad > Math.sqrt(W * W + H * H) + 160) shock = null; }
      var R = 170, hot = [], i, j, x, y, d, f, s, c, fade, rr, wx;
      ctx.fillStyle = 'rgba(255,255,255,0.14)';
      ctx.beginPath();
      for (j = 0; j * SP < H + SP; j++) {
        for (i = 0; i * SP < W + SP; i++) {
          x = i * SP + SP / 2; y = j * SP + SP / 2;
          fade = y > H * 0.7 ? clamp((H - y) / (H * 0.3), 0, 1) : 1;                  // the field melts away toward the bottom edge
          wx = clamp((x / W - 0.15) / 0.75, 0, 1); wx = wx * wx * (3 - 2 * wx);       // and is quietest under the headline, fullest behind the tools
          f = 0; s = 0; c = 0;
          if (!calm) {
            d = Math.sqrt((x - ptr.x) * (x - ptr.x) + (y - ptr.y) * (y - ptr.y));
            if (d < R) { f = 1 - d / R; f = f * f * ptr.k; }
            c = Math.exp(-Math.pow(((x * 0.8 + y * 0.6) / (W * 0.8 + H * 0.6) - centre) / 0.05, 2)) * 0.85;
            if (shock) { d = Math.sqrt((x - shock.x) * (x - shock.x) + (y - shock.y) * (y - shock.y)); s = Math.exp(-Math.pow((d - rad) / 64, 2)); }
          }
          if (f + s < 0.03 && c < 0.03) {
            rr = (0.7 + 0.9 * wx) * fade;
            if (rr > 0.15) { ctx.moveTo(x + rr, y); ctx.arc(x, y, rr, 0, 6.2832); }
          } else {
            hot.push(x, y, Math.min(1, f + s * 0.8), Math.min(1, c), fade);
          }
        }
      }
      ctx.fill();
      for (i = 0; i < hot.length; i += 5) {
        var h = hot[i + 2], cool = hot[i + 3], fd = hot[i + 4];
        var r1 = 255 + (BLUE[0] - 255) * cool, g1 = 255 + (BLUE[1] - 255) * cool, b1 = 255 + (BLUE[2] - 255) * cool;
        ctx.fillStyle = 'rgba(' + Math.round(r1 + (RED[0] - r1) * h) + ',' + Math.round(g1 + (RED[1] - g1) * h) + ',' + Math.round(b1 + (RED[2] - b1) * h) + ',' + (clamp(0.14 + 0.5 * cool + 0.86 * h, 0, 1) * fd).toFixed(3) + ')';
        ctx.beginPath();
        ctx.arc(hot[i], hot[i + 1], (1.15 + 1.1 * cool + 2.1 * h) * Math.max(fd, 0.2), 0, 6.2832);
        ctx.fill();
      }
    };
    var tick = function (now) {
      if (!(visible && !doc.hidden)) { drawing = false; return; }
      paint(now, false);
      raf(tick);
    };
    var wake = function () { if (!still && visible && !drawing && !doc.hidden) { drawing = true; raf(tick); } };
    fit();
    if (win.ResizeObserver) new ResizeObserver(fit).observe(hero); else win.addEventListener('resize', fit);
    if (!still) {
      new IntersectionObserver(function (e) { visible = e[0].isIntersecting; wake(); }).observe(hero);
      doc.addEventListener('visibilitychange', wake);
      hero.addEventListener('pointermove', function (e) {
        if (e.pointerType === 'touch') return;
        var r = hero.getBoundingClientRect();
        ptr.tx = e.clientX - r.left; ptr.ty = e.clientY - r.top;
        if (!ptr.on) { ptr.x = ptr.tx; ptr.y = ptr.ty; }
        ptr.on = true;
      });
      hero.addEventListener('pointerleave', function () { ptr.on = false; });
      doc.addEventListener('weam:connect-click', function () {                         // hero.js: every press of Connect sends a ring out from the stage
        var hr = hero.getBoundingClientRect(), st = hero.querySelector('[data-hero-stage]'), sr = st ? st.getBoundingClientRect() : hr;
        shock = { x: sr.left + sr.width / 2 - hr.left, y: sr.top + sr.height / 2 - hr.top, t0: win.performance.now() };
      });
    }
  }
})();
