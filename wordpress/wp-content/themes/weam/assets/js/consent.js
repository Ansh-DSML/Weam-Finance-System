/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/consent.js
 * DOES: Remembers whether the visitor allows anonymous usage counts, shows the choice banner when they have not chosen, and tells the other scripts (Task 10.4).
 * HOLDS: window.weamConsent { state() -> 'granted' | 'denied' | 'unset', grant(), deny(), open(), onChange(fn) }; the cookie weam_consent (granted or denied, 180 days, this site only,
 *       Secure on https); Global Privacy Control treated as "denied" without asking; the banner (equal Accept and Decline buttons, no focus stolen on load, focus returned when it was
 *       opened from the footer); a polite status message for screen readers; and a no-op window.weamTrack until tracking.js starts. Nothing is stored or sent before "granted".
 */
(function () {
  'use strict';
  var NAME = 'weam_consent', DAYS = 180, listeners = [], opener = null;

  function stored() {
    var m = document.cookie.match(/(?:^|;\s*)weam_consent=(granted|denied)(?:;|$)/);
    return m ? m[1] : '';
  }
  function state() {
    var c = stored();
    if (c) return c;
    return navigator.globalPrivacyControl === true ? 'denied' : 'unset';     // a browser that says "do not track me" is believed, no banner needed
  }
  function write(v) {
    document.cookie = NAME + '=' + v + '; Max-Age=' + (DAYS * 86400) + '; Path=/; SameSite=Lax' + (location.protocol === 'https:' ? '; Secure' : '');
  }
  function clearStored() {
    try { ['weam_sid', 'weam_utm', 'weam_cta'].forEach(function (k) { sessionStorage.removeItem(k); }); } catch (e) { /* storage blocked: nothing to clear */ }
  }
  function set(v) {
    var before = state();
    write(v);
    if (v === 'denied') clearStored();
    if (before !== v) listeners.slice().forEach(function (fn) { try { fn(v); } catch (e) { /* one listener must not stop the others */ } });
  }

  var banner = null, statusEl = null;
  function show(fromUser) {
    if (!banner) return;
    banner.hidden = false;
    if (fromUser) { var b = banner.querySelector('[data-consent-accept]'); if (b) b.focus(); }
  }
  function hide() {
    if (banner) banner.hidden = true;
    if (opener && document.contains(opener)) opener.focus();
    opener = null;
  }
  function choose(v) {
    set(v);
    hide();
    if (statusEl) statusEl.textContent = v === 'granted' ? 'Usage counts are on.' : 'Usage counts are off.';
  }

  window.weamConsent = {
    state: state,
    grant: function () { choose('granted'); },
    deny: function () { choose('denied'); },
    open: function () { show(true); },
    onChange: function (fn) { listeners.push(fn); }
  };
  if (!window.weamTrack) window.weamTrack = function () { /* no counting before the visitor agrees */ };

  function init() {
    banner = document.querySelector('[data-weam-consent]');
    statusEl = document.querySelector('[data-consent-status]');
    if (!banner) return;
    var accept = banner.querySelector('[data-consent-accept]'), decline = banner.querySelector('[data-consent-decline]');
    if (accept) accept.addEventListener('click', function () { choose('granted'); });
    if (decline) decline.addEventListener('click', function () { choose('denied'); });
    document.addEventListener('click', function (e) {
      var el = e.target.closest && e.target.closest('[data-consent-open]');
      if (el) { opener = el; show(true); }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !banner.hidden && stored()) hide();            // a banner reopened from the footer can be dismissed without a change
    });
    if (state() === 'unset') show(false);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
