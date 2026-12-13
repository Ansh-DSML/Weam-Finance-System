/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/deck.js
 * DOES: Turns the postcard stack in the services section into a scroll deck: as the visitor scrolls, the card in front is replaced by the next one, and the rest wait behind it as outlines.
 * HOLDS: A switch that only turns the deck on for a tall, wide screen where motion is allowed (otherwise the page keeps its plain stack of cards, which is complete on its own); one scroll listener that
 *       works out which card is in front and writes data-pos on every card (-1 gone, 0 front, 1 to 4 waiting as empty outlines) only when that changes; one dot button per card (named for screen readers, no numbers drawn) that scrolls to a card (so a keyboard user is never
 *       tied to the mouse wheel); tabindex -1 on links in cards that are not in front, so Tab never lands on something hidden. No inline style, no library, no network request.
 */
(function () {
  'use strict';
  var deck = document.querySelector('[data-deck]');
  if (!deck) return;
  var track = deck.querySelector('[data-deck-track]');
  var pin = deck.querySelector('[data-deck-pin]');
  var nav = deck.querySelector('[data-deck-nav]');
  var cards = Array.prototype.slice.call(deck.querySelectorAll('[data-dcard]'));
  var dots = nav ? Array.prototype.slice.call(nav.querySelectorAll('[data-to]')) : [];
  var n = cards.length;
  if (!track || !pin || n < 2 || !window.matchMedia) return;

  var wide = window.matchMedia('(min-width: 1000px) and (min-height: 700px)');
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  var active = -1, ticking = false;

  function pinTop() { return parseFloat(window.getComputedStyle(pin).top) || 0; }
  function range() { return Math.max(1, track.offsetHeight - pin.offsetHeight); }

  function pick() {
    var done = Math.min(range(), Math.max(0, pinTop() - track.getBoundingClientRect().top));
    return Math.min(n - 1, Math.floor((done / range()) * n));
  }

  function paint(i) {
    if (i === active) return;
    active = i;
    cards.forEach(function (c, k) {
      var pos = Math.max(-1, Math.min(4, k - i));
      c.setAttribute('data-pos', String(pos));
      Array.prototype.forEach.call(c.querySelectorAll('a, button'), function (el) { el.setAttribute('tabindex', pos === 0 ? '0' : '-1'); });
    });
    dots.forEach(function (d, k) { if (k === i) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); });
  }

  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () { ticking = false; paint(pick()); });
  }

  function goTo(i) {
    var top = track.getBoundingClientRect().top + window.pageYOffset - pinTop() + ((i + 0.5) / n) * range();
    window.scrollTo({ top: top, behavior: calm.matches ? 'auto' : 'smooth' });
  }

  function on() {
    deck.classList.add('is-on');
    track.style.setProperty('--n', String(n));
    if (nav) nav.hidden = false;
    active = -1;
    paint(pick());
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
  }

  function off() {
    window.removeEventListener('scroll', onScroll);
    window.removeEventListener('resize', onScroll);
    deck.classList.remove('is-on');
    track.style.removeProperty('--n');
    if (nav) nav.hidden = true;
    cards.forEach(function (c) {
      c.removeAttribute('data-pos');
      Array.prototype.forEach.call(c.querySelectorAll('a, button'), function (el) { el.removeAttribute('tabindex'); });
    });
    active = -1;
  }

  function sync() {
    var want = wide.matches && !calm.matches;
    var have = deck.classList.contains('is-on');
    if (want && !have) on(); else if (!want && have) off();
  }

  dots.forEach(function (d) {
    d.addEventListener('click', function () { goTo(parseInt(d.getAttribute('data-to'), 10) || 0); });
  });
  [wide, calm].forEach(function (q) {
    if (q.addEventListener) q.addEventListener('change', sync); else if (q.addListener) q.addListener(sync);
  });
  sync();
})();
