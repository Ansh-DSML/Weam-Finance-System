/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/product.js
 * DOES: Lets visitors filter a product page's feature matrix by size of brand.
 * HOLDS: The switch (hidden until this script runs, because without it the buttons would do nothing), row hiding by data-tier, the starting choice from ?size=
 *       (small or large, like the home page), the pressed state, and a polite announcement of how many capabilities are shown. No requests, no HTML from data.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-weam-matrix]');
  if (!root) return;
  var sw = root.querySelector('[data-matrix-switch]');
  var rows = [].slice.call(root.querySelectorAll('tbody tr'));
  var status = root.querySelector('[data-matrix-status]');
  if (!sw || !rows.length) return;
  var NAMES = { all: 'all capabilities', small: 'brands with 100 locations or fewer', large: 'brands with over 100 locations' };

  function choose(tier, announce) {
    var n = 0;
    rows.forEach(function (tr) {
      var t = tr.getAttribute('data-tier');
      var on = tier === 'all' || t === 'both' || t === tier;
      tr.hidden = !on;
      if (on) n++;
    });
    sw.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-tier') === tier)); });
    if (announce && status) status.textContent = 'Showing ' + n + ' ' + (n === 1 ? 'capability' : 'capabilities') + ' for ' + NAMES[tier];
  }
  sw.hidden = false;
  sw.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (b) choose(b.getAttribute('data-tier'), true);
  });
  var q = new URLSearchParams(location.search).get('size');
  var start = q === 'small' || q === '100-or-fewer' ? 'small' : (q === 'large' || q === 'over-100' ? 'large' : 'all');
  choose(start, false);
})();
