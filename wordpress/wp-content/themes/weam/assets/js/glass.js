/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/glass.js
 * DOES: Makes the liquid glass answer the pointer and the scroll: the header pill gets a stronger shadow once the page moves, a glass blob slides between the nav links, every glass surface carries a bright spot that
 *       follows the pointer, the hero's light and colour glows lean toward the pointer, and on the home page the glows behind the colour boxes drift a little as they scroll past.
 * HOLDS: One easing loop (requestAnimationFrame, only while something is still moving, then it stops by itself) that writes CSS custom properties through the CSSOM: --mx and --my on a glass surface, --bx, --by, --bw and --bh
 *       on the nav blob, --px and --py on the hero glows, --sx and --sy on the hero light, --par on a section. No inline style attribute, no library, no network request, nothing stored.
 *       The header class (is-scrolled) is the only thing that runs with reduced motion on; everything that moves is off then, and it stops cleanly if the setting is switched on while the page is open.
 *       Pointer effects need a mouse or pen (hover: hover and pointer: fine); touch screens get the static glass.
 */
(function () {
  'use strict';
  var calm = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var fine = window.matchMedia ? window.matchMedia('(hover: hover) and (pointer: fine)').matches : false;
  var raf = window.requestAnimationFrame ? window.requestAnimationFrame.bind(window) : function (f) { return window.setTimeout(f, 16); };
  var off = calm.matches;

  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

  /* ---- the header pill: a stronger shadow once the page has moved ---- */
  var header = document.querySelector('[data-site-header]');
  if (header) {
    var scrolled = false;
    var check = function () {
      var s = (window.pageYOffset || document.documentElement.scrollTop || 0) > 12;
      if (s !== scrolled) { scrolled = s; header.classList.toggle('is-scrolled', s); }
    };
    check();
    window.addEventListener('scroll', check, { passive: true });
  }

  /* ---- one easing loop for everything below: each body eases its numbers toward a target and says whether it is still moving ---- */
  var bodies = [], looping = false;
  function tick() {
    var i, moving = [];
    for (i = 0; i < bodies.length; i++) if (bodies[i].step()) moving.push(bodies[i]);
    bodies = moving;
    if (bodies.length && !off) raf(tick); else looping = false;
  }
  function wake(b) {
    if (off) return;
    if (bodies.indexOf(b) < 0) bodies.push(b);
    if (!looping) { looping = true; raf(tick); }
  }
  function ease(b, k) {                                   // move b.v toward b.t by the fraction k, per component; true while it has not arrived
    var moving = false, i;
    for (i = 0; i < b.v.length; i++) {
      var d = b.t[i] - b.v[i];
      if (Math.abs(d) > 0.05) { b.v[i] += d * k; moving = true; } else b.v[i] = b.t[i];
    }
    return moving;
  }

  /* ---- the nav blob: a glass chip that glides under the link the pointer is on, and settles on the current page's link (or hides) when it leaves ---- */
  var nav = document.querySelector('[data-nav]');
  if (nav && fine && !off) {
    var blob = document.createElement('span');
    blob.className = 'nav__blob';
    blob.setAttribute('aria-hidden', 'true');
    nav.appendChild(blob);
    nav.classList.add('has-blob');
    var placed = false;
    var tabOf = function (el) { return el && el.closest ? el.closest('.nav__item, .nav > a') : null; };
    var aim = function (tab) {
      if (!tab || off) return;
      var n = nav.getBoundingClientRect(), r = tab.getBoundingClientRect();
      if (!placed) {                                      // the first time it appears where the pointer is, it does not fly in from the corner
        blob.style.transition = 'none';
        blob.style.setProperty('--bx', (r.left - n.left).toFixed(1) + 'px');
        blob.style.setProperty('--by', (r.top - n.top).toFixed(1) + 'px');
        blob.style.setProperty('--bw', r.width.toFixed(1) + 'px');
        blob.style.setProperty('--bh', r.height.toFixed(1) + 'px');
        void blob.offsetWidth;
        blob.style.removeProperty('transition');
        placed = true;
      } else {
        blob.style.setProperty('--bx', (r.left - n.left).toFixed(1) + 'px');
        blob.style.setProperty('--by', (r.top - n.top).toFixed(1) + 'px');
        blob.style.setProperty('--bw', r.width.toFixed(1) + 'px');
        blob.style.setProperty('--bh', r.height.toFixed(1) + 'px');
      }
      nav.classList.add('is-aimed');
    };
    nav.addEventListener('pointerover', function (e) { if (e.pointerType !== 'touch') aim(tabOf(e.target)); });
    nav.addEventListener('focusin', function (e) { aim(tabOf(e.target)); });
    nav.addEventListener('pointerleave', function () { nav.classList.remove('is-aimed'); placed = false; });
    nav.addEventListener('focusout', function (e) { if (!nav.contains(e.relatedTarget)) { nav.classList.remove('is-aimed'); placed = false; } });
  }

  /* ---- the bright spot on glass: every glass surface has a small specular highlight at (--mx, --my); it follows the pointer while the pointer is over the surface and eases home when it leaves ---- */
  var GLASS = '.glass, .tool, .stmt, .hero__facts li, .site-header__pill, .site-header .btn--outline, .hero .btn--pilot, .home .path, .sections-nav__card, .mnav summary';
  var HOME = { x: 24, y: -20 };
  var spots = typeof WeakMap === 'function' ? new WeakMap() : null;
  var current = null;
  function spotOf(el) {
    var s = spots && spots.get(el);
    if (!s) {
      s = { el: el, v: [HOME.x, HOME.y], t: [HOME.x, HOME.y], step: null };
      s.step = function () {
        var moving = ease(s, 0.2);
        s.el.style.setProperty('--mx', s.v[0].toFixed(1) + '%');
        s.el.style.setProperty('--my', s.v[1].toFixed(1) + '%');
        if (!moving && s.t[0] === HOME.x && s.t[1] === HOME.y) { s.el.style.removeProperty('--mx'); s.el.style.removeProperty('--my'); }
        return moving;
      };
      if (spots) spots.set(el, s);
    }
    return s;
  }
  if (fine && !off && spots) {
    document.addEventListener('pointermove', function (e) {
      if (off || e.pointerType === 'touch') return;
      var el = e.target && e.target.closest ? e.target.closest(GLASS) : null;
      if (el !== current) {
        if (current) { var old = spotOf(current); old.t = [HOME.x, HOME.y]; wake(old); }
        current = el;
      }
      if (!current) return;
      var r = current.getBoundingClientRect();
      if (!r.width || !r.height) return;
      var s = spotOf(current);
      s.t = [clamp((e.clientX - r.left) / r.width * 100, -10, 110), clamp((e.clientY - r.top) / r.height * 100, -10, 110)];
      wake(s);
    }, { passive: true });
    document.documentElement.addEventListener('pointerleave', function () {
      if (current) { var s = spotOf(current); s.t = [HOME.x, HOME.y]; wake(s); current = null; }
    });
  }

  /* ---- the hero: a soft light under the glass follows the pointer, and the three colour glows lean toward it by different amounts (the far ones less), so the glass has something moving to refract ---- */
  var box = document.querySelector('[data-hero-box]');
  if (box && fine && !off) {
    var spot = box.querySelector('.hero__spot');
    var orbs = Array.prototype.slice.call(box.querySelectorAll('.hero__orb'));
    var hero = { v: [0, 0, 0, 0], t: [0, 0, 0, 0] };            // x and y of the light in px, x and y of the lean in -1 to 1
    hero.step = function () {
      var moving = ease(hero, 0.1);
      if (spot) { spot.style.setProperty('--sx', hero.v[0].toFixed(0) + 'px'); spot.style.setProperty('--sy', hero.v[1].toFixed(0) + 'px'); }
      orbs.forEach(function (o) { o.style.setProperty('--px', hero.v[2].toFixed(3)); o.style.setProperty('--py', hero.v[3].toFixed(3)); });
      return moving;
    };
    box.addEventListener('pointermove', function (e) {
      if (off || e.pointerType === 'touch') return;
      var r = box.getBoundingClientRect();
      hero.t = [e.clientX - r.left, e.clientY - r.top, clamp((e.clientX - r.left) / r.width * 2 - 1, -1, 1), clamp((e.clientY - r.top) / r.height * 2 - 1, -1, 1)];
      wake(hero);
    }, { passive: true });
    box.addEventListener('pointerleave', function () { hero.t[2] = 0; hero.t[3] = 0; wake(hero); });
  }

  /* ---- the home page boxes: their glows drift against the scroll, a little slower than the page, so the colour has depth. Only the boxes on screen are touched. ---- */
  if (document.body && document.body.classList.contains('home') && !off && 'IntersectionObserver' in window) {
    var secs = Array.prototype.slice.call(document.querySelectorAll('.sec--yellow, .sec--ink, .sec--deep, .sec--tint, #scale, .sections-nav'));
    var visible = [], pending = false;
    var paint = function () {
      pending = false;
      if (off) return;
      var vh = window.innerHeight || 800;
      visible.forEach(function (el) {
        var r = el.getBoundingClientRect();
        el.style.setProperty('--par', clamp((vh / 2 - (r.top + r.height / 2)) * 0.09, -70, 70).toFixed(1));
      });
    };
    var queue = function () { if (!pending) { pending = true; raf(paint); } };
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var i = visible.indexOf(en.target);
        if (en.isIntersecting && i < 0) visible.push(en.target);
        if (!en.isIntersecting && i >= 0) visible.splice(i, 1);
      });
      queue();
    });
    secs.forEach(function (el) { io.observe(el); });
    window.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue);
  }

  /* if the visitor turns reduced motion on while the page is open, put the moving parts back and stop */
  function stop() {
    off = true;
    bodies.length = 0;
    if (nav) { nav.classList.remove('has-blob', 'is-aimed'); }
    Array.prototype.forEach.call(document.querySelectorAll('[style*="--mx"], [style*="--par"], [style*="--px"], [style*="--sx"]'), function (el) {
      ['--mx', '--my', '--par', '--px', '--py', '--sx', '--sy'].forEach(function (p) { el.style.removeProperty(p); });
    });
  }
  if (calm.addEventListener) calm.addEventListener('change', function () { if (calm.matches) stop(); });
  else if (calm.addListener) calm.addListener(function () { if (calm.matches) stop(); });
})();
