/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/tiers.js
 * DOES: Makes the "100 or fewer / over 100" switcher a proper tabs widget.
 * HOLDS: WAI-ARIA tabs behaviour (click, Left/Right/Up/Down, Home, End, one tab stop with roving tabindex), the starting tab from ?size=small|large or
 *       #tier-large, and a gentle follow of the calculator (the "locations" slider picks the tab until the visitor chooses one themselves).
 */
(function () {
  'use strict';
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"][data-tier]'));
  if (tabs.length < 2) return;
  var touched = false;

  function select(tier, focus) {
    tabs.forEach(function (t) {
      var on = t.getAttribute('data-tier') === tier;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      var panel = document.getElementById(t.getAttribute('aria-controls'));
      if (panel) panel.hidden = !on;
      if (on && focus) t.focus();
    });
  }
  function tierFromLocations(n) { return n > 100 ? 'large' : 'small'; }

  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { touched = true; select(t.getAttribute('data-tier'), false); });
    t.addEventListener('keydown', function (e) {
      var next = null;
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = (i + 1) % tabs.length;
      else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = (i - 1 + tabs.length) % tabs.length;
      else if (e.key === 'Home') next = 0;
      else if (e.key === 'End') next = tabs.length - 1;
      if (next === null) return;
      e.preventDefault();
      touched = true;
      select(tabs[next].getAttribute('data-tier'), true);
    });
  });

  var size = new URLSearchParams(location.search).get('size');
  if (size === 'large' || size === 'over-100' || location.hash === '#tier-large') { touched = true; select('large', false); }
  else if (size === 'small' || size === '100-or-fewer') { touched = true; select('small', false); }

  document.addEventListener('weam:calc-input', function (e) {
    if (!touched && e.detail && e.detail.locations) select(tierFromLocations(e.detail.locations), false);
  });
})();
