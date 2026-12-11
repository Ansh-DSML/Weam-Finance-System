/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/tracking.js
 * DOES: Sends lightweight CTA and funnel events to the lead service (/api/v1/leads/events).
 * HOLDS: A tiny sendBeacon wrapper plus automatic tracking of clicks on [data-cta] and the
 *       hero-complete event.
 */
(function () {
  'use strict';
  var cfg = window.WEAM || {};
  var base = cfg.apiBase || '/api/v1';
  function send(name, props) {
    var body = JSON.stringify({ name: name, path: location.pathname, props: props || {}, ts: Date.now() });
    if (navigator.sendBeacon) {
      navigator.sendBeacon(base + '/leads/events', new Blob([body], { type: 'application/json' }));
    } else {
      fetch(base + '/leads/events', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: body, keepalive: true });
    }
  }
  window.weamTrack = send;
  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-cta]');
    if (el) send('cta_click', { cta: el.getAttribute('data-cta'), where: el.getAttribute('data-where') || '' });
  });
  document.addEventListener('weam:hero-complete', function () { send('hero_complete'); });
})();
