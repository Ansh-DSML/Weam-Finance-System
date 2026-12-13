/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/tiers.js
 * DOES: Marks which of the two plan cards fits the visitor (100 locations or fewer, or over 100).
 * HOLDS: Reads ?size=small|large on arrival, then follows the calculator's "locations" slider through the weam:calc-input event. The matching card gets .is-match
 *       (an outline and a "your size" tag); the other card is left as it is. Nothing is hidden, so both plans are always readable. No inline script.
 */
(function () {
  'use strict';
  var cards = Array.prototype.slice.call(document.querySelectorAll('[data-path]'));
  if (cards.length < 2) return;

  function mark(which) {
    cards.forEach(function (c) { c.classList.toggle('is-match', c.getAttribute('data-path') === which); });
  }
  var size = new URLSearchParams(location.search).get('size');
  if (size === 'large' || size === 'over-100') mark('large');
  else if (size === 'small' || size === '100-or-fewer') mark('small');

  document.addEventListener('weam:calc-input', function (e) {
    if (e.detail && e.detail.locations) mark(e.detail.locations > 100 ? 'large' : 'small');
  });
})();
