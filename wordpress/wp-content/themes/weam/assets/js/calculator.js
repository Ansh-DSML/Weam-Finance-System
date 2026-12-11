/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/calculator.js
 * DOES: Drives the 'Leakage and hours saved' calculator: reads the sliders and calls the
 *       calculator service.
 * HOLDS: Debounced POST to /api/v1/calculator/estimate and rendering of the response, including
 *       the assumptions the service used.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-weam-calc]');
  if (!root) return;
  var base = (window.WEAM && window.WEAM.apiBase) || '/api/v1';
  var money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 });
  var out = {
    leak: root.querySelector('[data-out="leak"]'),
    hours: root.querySelector('[data-out="hours"]'),
    path: root.querySelector('[data-out="path"]'),
    note: root.querySelector('[data-out="note"]')
  };
  function val(name) { return Number(root.querySelector('[name="' + name + '"]').value); }
  function paint() {
    root.querySelectorAll('input[type=range]').forEach(function (i) {
      var o = root.querySelector('output[for="' + i.name + '"]');
      var v = Number(i.value);
      o.textContent = i.name === 'avg_unit_revenue' ? money.format(v) : (i.name === 'royalty_rate_pct' ? v + '%' : v);
    });
  }
  var t;
  function run() {
    paint();
    clearTimeout(t);
    t = setTimeout(function () {
      var payload = {
        locations: val('locations'),
        avg_unit_revenue: val('avg_unit_revenue'),
        royalty_rate_pct: val('royalty_rate_pct'),
        close_days: val('close_days')
      };
      fetch(base + '/calculator/estimate', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (j) {
          out.leak.textContent = money.format(j.annual_leakage_usd);
          out.hours.textContent = '~' + j.hours_reclaimed_per_quarter + ' hrs / quarter';
          out.path.textContent = j.recommended_path_label;
          out.note.textContent = j.disclaimer;
        })
        .catch(function () { out.note.textContent = 'Estimate is unavailable right now. Please try again.'; });
    }, 150);
  }
  root.addEventListener('input', run);
  run();
})();
