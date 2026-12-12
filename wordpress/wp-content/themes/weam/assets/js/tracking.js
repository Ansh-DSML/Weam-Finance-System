/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/tracking.js
 * DOES: Sends lightweight funnel events to the lead service (/api/v1/leads/events), never blocking or breaking the page, and only after the visitor has accepted usage counts.
 * HOLDS: Nothing runs, is stored or is sent until window.weamConsent says "granted" (consent.js, Task 10.4); if that script is missing the answer is "no". Then: an anonymous per-tab
 *       session id (sessionStorage, random, not an identity), a sendBeacon wrapper, and automatic events:
 *       hero_view (hero at least half visible, once), connect_click, hero_complete, cta_click on any [data-cta], lead_submitted (sent by forms.js).
 *       Funnel: hero_view -> connect_click -> hero_complete -> cta_click -> lead_submitted. It also remembers, for the session only, the campaign tags
 *       (utm_*) of the landing page and which button was clicked, so the lead form can say where a request came from. Declining (or withdrawing) stops all of it and clears those keys.
 */
(function () {
  'use strict';
  var cfg = window.WEAM || {};
  var base = cfg.apiBase || '/api/v1';
  var consent = window.weamConsent;
  function allowed() { return !!consent && consent.state() === 'granted'; }

  function randomId() {
    var out = '', bytes = null, c = window.crypto;
    if (c && c.getRandomValues) { bytes = new Uint8Array(12); c.getRandomValues(bytes); }
    for (var i = 0; i < 12; i++) out += ((bytes ? bytes[i] : Math.floor(Math.random() * 256)) + 256).toString(16).slice(1);
    return out;                                          // 24 hex characters
  }
  var sid = '';
  function session() {
    if (sid) return sid;
    try {
      sid = sessionStorage.getItem('weam_sid');
      if (!sid) { sid = randomId(); sessionStorage.setItem('weam_sid', sid); }
    } catch (e) { sid = sid || randomId(); }             // storage blocked: one id per page load, never an error
    return sid;
  }

  function send(name, props) {
    if (!allowed()) return;
    try {
      var body = JSON.stringify({ name: name, sid: session(), path: location.pathname, props: props || {}, ts: Date.now() });
      if (navigator.sendBeacon) {
        navigator.sendBeacon(base + '/leads/events', new Blob([body], { type: 'application/json' }));
      } else {
        fetch(base + '/leads/events', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: body, keepalive: true });
      }
    } catch (e) { /* tracking must never break the page */ }
  }
  function rememberCampaign() {
    try {                                                // campaign tags from the landing URL, kept for this tab session only
      var q = new URLSearchParams(location.search), utm = {}, any = false;
      ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'].forEach(function (k) { if (q.get(k)) { utm[k] = q.get(k).slice(0, 100); any = true; } });
      if (any) sessionStorage.setItem('weam_utm', JSON.stringify(utm));
    } catch (e) { /* storage blocked: the form still works, only attribution is lost */ }
  }
  window.weamTrack = send;                               // other scripts call this; it does nothing until consent is granted

  document.addEventListener('click', function (e) {
    if (!allowed()) return;
    var el = e.target.closest && e.target.closest('[data-cta]');
    if (el) {
      var where = el.getAttribute('data-where') || '';
      send('cta_click', { cta: el.getAttribute('data-cta'), where: where });
      try { sessionStorage.setItem('weam_cta', JSON.stringify({ path: location.pathname, where: where.slice(0, 40) })); } catch (err) { /* ignore */ }
    }
  });
  document.addEventListener('weam:connect-click', function () { send('connect_click'); });
  document.addEventListener('weam:hero-complete', function () { send('hero_complete'); });

  var watching = false;
  function watchHero() {
    var hero = document.querySelector('[data-weam-hero]');
    if (!hero || watching) return;
    watching = true;
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        if (entries.some(function (en) { return en.isIntersecting; })) { send('hero_view'); io.disconnect(); }
      }, { threshold: 0.5 });
      io.observe(hero);
    } else {
      send('hero_view');
    }
  }
  function start() { rememberCampaign(); watchHero(); }

  if (consent) consent.onChange(function (s) { if (s === 'granted') start(); });
  if (allowed()) start();
})();
