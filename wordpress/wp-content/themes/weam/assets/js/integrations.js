/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/integrations.js
 * DOES: Lets visitors narrow the connector wall by category.
 * HOLDS: Shows the category buttons (they are hidden until this script runs, because without it they would do nothing), hides and shows the cards the server already
 *       wrote, keeps the pressed state, and announces how many are shown. It makes no request: the wall is part of the page.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-weam-wall]');
  if (!root) return;
  var pills = root.querySelector('[data-wall-pills]');
  var items = [].slice.call(root.querySelectorAll('[data-wall-grid] > li'));
  var status = root.querySelector('[data-wall-status]');
  if (!pills || !items.length) return;

  function show(key, label) {
    var n = 0;
    items.forEach(function (li) {
      var on = key === 'all' || li.getAttribute('data-category') === key;
      li.hidden = !on;
      if (on) n++;
    });
    if (status) status.textContent = 'Showing ' + n + ' ' + (n === 1 ? 'connector' : 'connectors') + (key === 'all' ? '' : ' in ' + label.replace(/\s*\(\d+\)$/, ''));
  }
  pills.hidden = false;
  pills.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    pills.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    show(b.getAttribute('data-k'), b.textContent);
  });
})();
