/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/integrations.js
 * DOES: Lets visitors narrow the full connector list by category, and open it on one kind of tool from that kind's block.
 * HOLDS: Shows the category buttons and the "show them" buttons (hidden until this script runs, because without it they would do nothing), hides and shows the tiles the server already
 *       wrote, keeps the pressed state, announces how many are shown, and opens the folded list on the chosen category. It makes no request: the wall is part of the page.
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
  function press(b) {
    pills.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    show(b.getAttribute('data-k'), b.textContent);
  }
  pills.hidden = false;
  pills.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (b) press(b);
  });
  var dir = root.querySelector('[data-wall-dir]');
  [].forEach.call(root.querySelectorAll('[data-open-cat]'), function (open) {
    open.hidden = false;
    open.addEventListener('click', function () {
      var b = pills.querySelector('button[data-k="' + open.getAttribute('data-open-cat') + '"]');
      if (!b) return;
      if (dir) dir.open = true;
      press(b);
      pills.scrollIntoView({ block: 'start' });
    });
  });
})();
