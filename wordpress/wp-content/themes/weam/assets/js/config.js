/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/config.js
 * DOES: Hands the page's settings to the other scripts without any inline script (the Content-Security-Policy allows none).
 * HOLDS: Reads the JSON block #weam-config (printed by inc/enqueue.php, a data block the browser never runs) and exposes it as window.WEAM: apiBase, logoBase, logos, gaId.
 *       Bad or missing JSON gives an empty object, so every other script falls back to its own default.
 */
(function () {
  'use strict';
  var el = document.getElementById('weam-config'), cfg = {};
  if (el) { try { cfg = JSON.parse(el.textContent) || {}; } catch (e) { cfg = {}; } }
  window.WEAM = (cfg && typeof cfg === 'object') ? cfg : {};
})();
