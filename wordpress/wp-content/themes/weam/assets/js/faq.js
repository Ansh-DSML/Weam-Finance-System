/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/faq.js
 * DOES: Topic chips for the FAQ: pressing one shows only that topic's questions.
 * HOLDS: No network, no storage. The chips are hidden until this script runs, so without it every question is simply listed.
 */
(function () {
  'use strict';
  var box = document.querySelector('[data-faq]');
  if (!box) return;
  var chips = box.querySelector('[data-faq-chips]');
  if (!chips) return;
  chips.hidden = false;
  var items = Array.prototype.slice.call(box.querySelectorAll('details[data-cat]'));
  var btns = Array.prototype.slice.call(chips.querySelectorAll('[data-faq-cat]'));
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var cat = b.getAttribute('data-faq-cat');
      btns.forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
      items.forEach(function (d) { d.hidden = !!cat && d.getAttribute('data-cat') !== cat; });
    });
  });
})();
