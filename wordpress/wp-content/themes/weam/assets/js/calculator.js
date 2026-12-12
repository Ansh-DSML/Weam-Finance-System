/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/calculator.js
 * DOES: Drives the 'Leakage and hours saved' calculator: reads the sliders, asks the calculator service, and shows the answer, the range and the working.
 * HOLDS: Debounced GET /api/v1/calculator/estimate (cacheable at the gateway), readable slider values with screen-reader value text, the result persisting in the
 *       address (#calc=locations,sales,royalty,days: a hash, so the page cache is untouched), a polite announcement once the visitor stops moving a slider, the "how this
 *       is calculated" steps, highlighting of the suggested call to action (both carry ?locations=N), and the calc_used event (inputs only, no personal data).
 *       The first request waits until the section is near the screen: most visitors never get there.
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-weam-calc]');
  if (!root) return;
  var base = (window.WEAM && window.WEAM.apiBase) || '/api/v1';
  var money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 });
  var num = new Intl.NumberFormat('en-US');
  var NAMES = ['locations', 'avg_unit_revenue', 'royalty_rate_pct', 'close_days'];
  var inputs = {};
  NAMES.forEach(function (n) { inputs[n] = root.querySelector('[name="' + n + '"]'); });
  var out = {};
  ['leak', 'range', 'hours', 'path', 'note', 'rec', 'formula', 'announce'].forEach(function (k) { out[k] = root.querySelector('[data-out="' + k + '"]'); });
  var CTA_LABEL = { book: 'Book a call', pilot: 'Request a pilot' };

  function val(n) { return Number(inputs[n].value); }
  function shown(n, v) {
    return n === 'avg_unit_revenue' ? money.format(v) : n === 'royalty_rate_pct' ? v + '%' : n === 'locations' ? num.format(v) : String(v);
  }
  function spoken(n, v) {
    return n === 'avg_unit_revenue' ? money.format(v) + ' per location per year' : n === 'royalty_rate_pct' ? v + ' percent' : n === 'locations' ? num.format(v) + ' locations' : v + ' days';
  }
  function paint() {
    NAMES.forEach(function (n) {
      var v = val(n), o = root.querySelector('[data-out-for="' + n + '"]');
      if (o) o.textContent = shown(n, v);
      inputs[n].setAttribute('aria-valuetext', spoken(n, v));
    });
  }

  /* ---- the result stays in the address, so a reload or a shared link shows the same scenario ---- */
  function fromHash() {
    var m = /^#calc=([\d.]+(?:,[\d.]+){3})$/.exec(location.hash);
    if (!m) return false;
    var parts = m[1].split(',');
    if (parts.some(function (p) { return !/^\d+(\.\d+)?$/.test(p); })) return false;
    NAMES.forEach(function (n, i) { inputs[n].value = parts[i]; });        // a range input clamps to min/max and snaps to its step by itself
    return true;
  }
  function toHash() {
    try { history.replaceState(null, '', location.pathname + location.search + '#calc=' + NAMES.map(val).join(',')); } catch (e) { /* ignore */ }
  }

  /* ---- showing a result ---- */
  function carry(n) {                              // the form page reads ?locations= client side, so the page cache is not involved
    root.querySelectorAll('a[data-cta]').forEach(function (a) {
      var u = new URL(a.getAttribute('href'), location.href);
      u.searchParams.set('locations', String(n));
      a.setAttribute('href', u.pathname + u.search);
    });
  }
  function render(j, locations) {
    out.leak.textContent = money.format(j.annual_leakage_usd);
    out.range.textContent = 'Likely range ' + money.format(j.annual_leakage_low_usd) + ' to ' + money.format(j.annual_leakage_high_usd);
    out.hours.textContent = '~' + j.hours_reclaimed_per_quarter + ' hrs / quarter';
    out.path.textContent = j.recommended_path_label;
    out.note.textContent = j.disclaimer;
    out.formula.textContent = '';
    (j.formula || []).forEach(function (s) {
      var li = document.createElement('li'), b = document.createElement('strong');
      b.textContent = s.label + ': ';
      li.appendChild(b); li.appendChild(document.createTextNode(s.value));
      out.formula.appendChild(li);
    });
    var rec = j.recommended_cta;
    root.querySelectorAll('a[data-cta]').forEach(function (a) { a.classList.toggle('is-recommended', a.getAttribute('data-cta') === rec); });
    out.rec.hidden = false;
    out.rec.textContent = 'Suggested next step: ' + (CTA_LABEL[rec] || '');
    carry(locations);
    root.setAttribute('data-ready', 'true');
    return 'Estimated annual leakage ' + money.format(j.annual_leakage_usd) + ', likely range ' + money.format(j.annual_leakage_low_usd) + ' to ' + money.format(j.annual_leakage_high_usd) +
      '. About ' + j.hours_reclaimed_per_quarter + ' finance hours reclaimed per quarter. Suggested next step: ' + (CTA_LABEL[rec] || '') + '.';
  }

  var seq = 0, timer, announceTimer, usedTimer, lastUsed = 0, touched = false;
  function fetchEstimate(announce) {
    var mine = ++seq, q = NAMES.map(function (n) { return n + '=' + encodeURIComponent(val(n)); }).join('&'), locations = val('locations');
    var ctl = ('AbortController' in window) ? new AbortController() : null;
    root.setAttribute('aria-busy', 'true');
    fetch(base + '/calculator/estimate?' + q, { signal: ctl ? ctl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (j) {
        if (mine !== seq) return;                                   // a newer slider position already asked: this answer is out of date
        var sentence = render(j, locations);
        if (announce) { clearTimeout(announceTimer); announceTimer = setTimeout(function () { out.announce.textContent = sentence; }, 700); }
        if (touched) used(j);
      })
      .catch(function () { if (mine === seq) out.note.textContent = 'Estimate is unavailable right now. Please try again.'; })
      .then(function () { if (mine === seq) root.removeAttribute('aria-busy'); });
  }
  function used(j) {                                               // one event per burst of slider use, never more than one every 30 s; inputs only
    clearTimeout(usedTimer);
    usedTimer = setTimeout(function () {
      if (Date.now() - lastUsed < 30000 || !window.weamTrack) return;
      lastUsed = Date.now();
      window.weamTrack('calc_used', { locations: val('locations'), avg_unit_revenue: val('avg_unit_revenue'), royalty_rate_pct: val('royalty_rate_pct'),
                                       close_days: val('close_days'), path: j.recommended_path, cta: j.recommended_cta });
    }, 1500);
  }
  function run(announce) { paint(); clearTimeout(timer); timer = setTimeout(function () { fetchEstimate(announce); }, 150); }

  root.addEventListener('input', function () {
    touched = true;
    document.dispatchEvent(new CustomEvent('weam:calc-input', { detail: { locations: val('locations') } }));   // the two-tier switcher may follow
    toHash();
    run(true);
  });

  var hadHash = fromHash();
  paint();
  if (hadHash) {
    document.dispatchEvent(new CustomEvent('weam:calc-input', { detail: { locations: val('locations') } }));
    run(false);
    var s = document.getElementById('calculator');                // a shared link lands on the calculator
    if (s && s.scrollIntoView) s.scrollIntoView();
  } else if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      if (entries.some(function (e) { return e.isIntersecting; })) { io.disconnect(); run(false); }
    }, { rootMargin: '400px 0px' });
    io.observe(root);
  } else {
    run(false);
  }
})();
