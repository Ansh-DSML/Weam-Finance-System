/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/integrations.js
 * DOES: Loads the connector catalogue from the integrations service and filters it by category
 *       pills.
 * HOLDS: Fetch of /api/v1/integrations/catalogue, DOM rendering of the logo wall, graceful
 *       fallback to text when a logo file is missing.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-weam-wall]');
  if (!root) return;
  var base = (window.WEAM && window.WEAM.apiBase) || '/api/v1';
  var logos = (window.WEAM && window.WEAM.logoBase) || '';
  var grid = root.querySelector('[data-wall-grid]');
  var pills = root.querySelector('[data-wall-pills]');
  var all = [], active = 'all';

  function esc(s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; }
  function render() {
    grid.innerHTML = all.filter(function (c) { return active === 'all' || c.category === active; }).map(function (c) {
      return '<div class="wall__item"><img src="' + logos + '/tools/' + esc(c.slug) + '.svg" alt="" onerror="this.style.display=\'none\'">' +
        '<b>' + esc(c.name) + '</b><small>' + esc(c.sync_label) + '</small></div>';
    }).join('');
  }
  fetch(base + '/integrations/catalogue').then(function (r) { return r.json(); }).then(function (j) {
    all = j.items;
    var cats = ['all'].concat(j.categories.map(function (c) { return c.key; }));
    var names = { all: 'All' }; j.categories.forEach(function (c) { names[c.key] = c.label; });
    pills.innerHTML = cats.map(function (k) { return '<button type="button" aria-pressed="' + (k === 'all') + '" data-k="' + esc(k) + '">' + esc(names[k]) + '</button>'; }).join('');
    pills.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      active = b.getAttribute('data-k');
      pills.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      render();
    });
    render();
  }).catch(function () { grid.textContent = 'Connector list is unavailable right now.'; });
})();
