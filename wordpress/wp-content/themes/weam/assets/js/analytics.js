/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/analytics.js
 * DOES: Loads Google Analytics only when a measurement id is configured AND the visitor has accepted usage counts (Task 10.4). Without both, nothing is loaded.
 * HOLDS: The id check (G- followed by letters and digits), Consent Mode defaults that keep advertising storage off, IP anonymisation and no advertising signals,
 *       loading on "granted", and switching collection off again if the visitor withdraws. The site's own anonymous counts (tracking.js) work without this file.
 */
(function () {
  'use strict';
  var id = (window.WEAM || {}).gaId, consent = window.weamConsent, loaded = false;
  if (!consent || typeof id !== 'string' || !/^G-[A-Z0-9]{6,14}$/.test(id)) return;
  function load() {
    if (loaded) { window['ga-disable-' + id] = false; return; }
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    window.gtag = gtag;
    gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
    gtag('js', new Date());
    gtag('config', id, { anonymize_ip: true, allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    document.head.appendChild(s);
  }
  function stop() { window['ga-disable-' + id] = true; if (window.gtag) window.gtag('consent', 'update', { analytics_storage: 'denied' }); }
  if (consent.state() === 'granted') load();
  consent.onChange(function (s) { if (s === 'granted') load(); else stop(); });
})();
