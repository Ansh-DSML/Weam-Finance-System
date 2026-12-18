/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/calculator.js
 * DOES: Drives the 'Leakage and hours saved' calculator: reads the sliders, asks the calculator service, and shows the answer, the range and the working.
 * HOLDS: Debounced GET /api/v1/calculator/estimate (cacheable at the gateway), readable slider values with screen-reader value text, the result persisting in the
 *       address (#calc=locations,sales,royalty,days: a hash, so the page cache is untouched), a polite announcement once the visitor stops moving a slider, the "how this
 *       is calculated" steps, highlighting of the suggested call to action (both carry ?locations=N), and the calc_used event (inputs only, no personal data).
 *       The first request waits until the section is near the screen: most visitors never get there. If the service does not answer (it is down, or the network drops), the same
 *       maths runs on the page (localEstimate, whole-number arithmetic so it rounds exactly like the service's Decimal code; a test compares the two over a grid) and the note says so,
 *       so the sliders always move the figure. The service stays the source of truth: its answer replaces the local one as soon as it is back.
 */
(function () {
  'use strict';

  /* ---- the same estimate as services/calculator, for when the service does not answer. Settings are the service defaults (docs/CALCULATOR_ASSUMPTIONS.md). ---- */
  var SET = { under: 1, underLow: 0.5, underHigh: 1.5, minutes: 12, share: 70, shareLow: 50, shareHigh: 85, pilotUsd: 50000, baseClose: 20, labels: { full_system: 'All-in-one finance system', overlay: 'Intelligence layer on top of your systems' } };
  function div(n, d) { return Math.floor((2 * n + d) / (2 * d)); }              // round half up, for whole numbers (the service uses ROUND_HALF_UP)
  function usd(n) { return '$' + n.toLocaleString('en-US'); }
  function localEstimate(locations, sales, ratePct, closeDays) {
    var loc = Math.round(locations), s = Math.round(sales), r3 = Math.round(ratePct * 1000), days = Math.round(closeDays);
    function leak(u) { return div(loc * s * r3 * u, 10000000); }                  // locations x sales x rate% x unreported%
    function hrs(sh) { return div(loc * SET.minutes * 3 * sh * days, 60 * 100 * SET.baseClose); }
    var base = div(loc * s * r3, 100000), exp = leak(SET.under), lo = leak(SET.underLow), hi = leak(SET.underHigh);
    var h = hrs(SET.share), hl = hrs(SET.shareLow), hh = hrs(SET.shareHigh), path = loc <= 100 ? 'full_system' : 'overlay';
    return {
      annual_leakage_usd: exp, annual_leakage_low_usd: lo, annual_leakage_high_usd: hi,
      hours_reclaimed_per_quarter: h, hours_reclaimed_low: hl, hours_reclaimed_high: hh,
      recommended_path: path, recommended_path_label: SET.labels[path], recommended_cta: exp >= SET.pilotUsd ? 'pilot' : 'book',
      formula: [
        { label: 'Royalties your brand should collect each year', value: loc.toLocaleString('en-US') + ' locations x ' + usd(s) + ' sales x ' + ratePct + '% = ' + usd(base) },
        { label: 'Share assumed to go unreported', value: SET.under + '% (range ' + SET.underLow + '% to ' + SET.underHigh + '%)' },
        { label: 'Annual leakage', value: usd(base) + ' x ' + SET.under + '% = ' + usd(exp) + ' (range ' + usd(lo) + ' to ' + usd(hi) + ')' },
        { label: 'Manual reconciliation time', value: SET.minutes + ' minutes per location per month, scaled by your ' + days + '-day close against a ' + SET.baseClose + '-day reference' },
        { label: 'Share Weam can automate', value: SET.share + '% (range ' + SET.shareLow + '% to ' + SET.shareHigh + '%)' },
        { label: 'Hours reclaimed per quarter', value: h + ' (range ' + hl + ' to ' + hh + ')' }
      ],
      disclaimer: 'Illustrative estimate assuming ' + SET.under + '% of royalty-bearing sales go unreported. Your real figure comes from the pilot.'
    };
  }
  window.weamCalcLocal = localEstimate;                                           // read by the test that checks it against the service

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
      var lo = Number(inputs[n].min), hi = Number(inputs[n].max);
      inputs[n].style.setProperty('--p', (hi > lo ? Math.round((v - lo) / (hi - lo) * 1000) / 10 : 0) + '%');          // how much of the track is filled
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
    var mine = ++seq, q = NAMES.map(function (n) { return n + '=' + encodeURIComponent(val(n)); }).join('&'), locations = val('locations'), sales = val('avg_unit_revenue'), rate = val('royalty_rate_pct'), days = val('close_days');
    var ctl = ('AbortController' in window) ? new AbortController() : null;
    root.setAttribute('aria-busy', 'true');
    fetch(base + '/calculator/estimate?' + q, { signal: ctl ? ctl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (j) { return { j: j, local: false }; }, function () { return { j: localEstimate(locations, sales, rate, days), local: true }; })   // no answer: work it out here
      .then(function (res) {
        if (mine !== seq) return;                                   // a newer slider position already asked: this answer is out of date
        var sentence = render(res.j, locations);
        root.setAttribute('data-source', res.local ? 'page' : 'service');
        if (res.local) out.note.textContent += ' Worked out on this page because the live service did not answer.';
        if (announce) { clearTimeout(announceTimer); announceTimer = setTimeout(function () { out.announce.textContent = sentence; }, 700); }
        if (touched) used(res.j);
      })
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
