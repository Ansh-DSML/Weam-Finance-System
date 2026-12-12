/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/forms.js
 * DOES: Runs the Book a call and Request a pilot forms: checks the fields, shows what is wrong next to each field, sends the request to the lead service
 *       and replaces the form with a thank-you panel. The page does not reload or redirect.
 * HOLDS: Validation that mirrors the server rules, per-field errors tied to the inputs (aria-invalid, aria-describedby), an error summary that takes focus,
 *       the answers for 201 / 422 (field errors) / 429 / server error / network failure / timeout, prefill from ?locations= and ?stack=, UTM and CTA origin
 *       (remembered by tracking.js), double-submit protection, and form_start / form_error / lead_submitted events (field names only, never values).
 */
(function () {
  'use strict';
  var base = (window.WEAM && window.WEAM.apiBase) || '/api/v1';
  var params = new URLSearchParams(location.search);
  var UTM_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var TIMEOUT_MS = 15000;

  function track(name, props) { if (window.weamTrack) window.weamTrack(name, props || {}); }

  function readUtm() {
    var utm = {};
    try { utm = JSON.parse(sessionStorage.getItem('weam_utm') || '{}') || {}; } catch (e) { utm = {}; }   // first landing page's campaign tags
    UTM_KEYS.forEach(function (k) { if (params.get(k)) utm[k] = params.get(k); });                        // this page's tags win
    return utm;
  }
  function entryPoint() {
    try {
      var c = JSON.parse(sessionStorage.getItem('weam_cta') || 'null');           // the button that brought the visitor here
      if (c && c.path) return (c.path + (c.where ? '#' + c.where : '')).slice(0, 200);
    } catch (e) { /* ignore */ }
    return location.pathname;
  }

  /* The same rules as the lead service (LeadIn), so most mistakes are caught before a request is sent. */
  var RULES = {
    name: function (v) { return v.length >= 2 ? '' : 'Enter your name.'; },
    email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? '' : 'Enter a work email like name@company.com.'; },
    company: function (v) { return v.length >= 2 ? '' : 'Enter your company name.'; },
    locations: function (v) { return /^\d+$/.test(v) && +v >= 1 && +v <= 5000 ? '' : 'Enter how many locations you have, as a whole number from 1 to 5000.'; },
    consent: function (v, el) { return el.checked ? '' : 'Please tick the box so we can reply to you.'; }
  };

  document.querySelectorAll('form[data-weam-form]').forEach(function (form) {
    var kind = form.getAttribute('data-weam-form');
    var wrap = form.closest('[data-weam-formwrap]') || form.parentNode;
    var summary = form.querySelector('[data-summary]');
    var summaryList = form.querySelector('[data-summary-list]');
    var summaryTitle = form.querySelector('[data-summary-title]');
    var msg = form.querySelector('[data-msg]');
    var btn = form.querySelector('button[type=submit]');
    var label = btn.textContent;
    var done = wrap.querySelector('[data-done]');
    var busy = false, started = false;

    function field(name) { return form.querySelector('[name="' + name + '"]'); }
    function errEl(name) { return form.querySelector('#f-' + name + '-err'); }

    function setError(name, text) {
      var el = field(name), err = errEl(name);
      if (!el || !err) return false;
      if (text) { err.textContent = text; err.hidden = false; el.setAttribute('aria-invalid', 'true'); }
      else { err.textContent = ''; err.hidden = true; el.removeAttribute('aria-invalid'); }
      return true;
    }
    function clearAll() {
      form.querySelectorAll('[data-field]').forEach(function (f) { setError(f.getAttribute('data-field'), ''); });
      summary.hidden = true; summaryList.innerHTML = ''; msg.textContent = ''; msg.className = 'form__msg';
    }
    function showProblems(problems, title) {
      summaryList.innerHTML = '';
      Object.keys(problems).forEach(function (name) {
        var li = document.createElement('li'), target = field(name);
        if (target) {
          var a = document.createElement('a');
          a.href = '#' + target.id; a.textContent = problems[name];
          a.addEventListener('click', function (e) { e.preventDefault(); target.focus(); });
          li.appendChild(a);
        } else { li.textContent = problems[name]; }
        summaryList.appendChild(li);
        setError(name, problems[name]);
      });
      summaryTitle.textContent = title || 'Please fix the highlighted fields.';
      summary.hidden = false;
      summary.focus();
    }
    function showMessage(text) {                 // problems that are not about one field (busy network, server down)
      summaryList.innerHTML = ''; summaryTitle.textContent = text; summary.hidden = false; summary.focus();
    }

    function values() {
      var v = {};
      ['name', 'email', 'company', 'locations', 'stack', 'message', 'website'].forEach(function (n) { var el = field(n); v[n] = el ? el.value.trim() : ''; });
      return v;
    }
    function validate(v) {
      var problems = {};
      Object.keys(RULES).forEach(function (n) { var m = RULES[n](v[n] || '', field(n)); if (m) problems[n] = m; });
      return problems;
    }

    function prefill() {
      var loc = params.get('locations'), el = field('locations');
      if (el && loc && /^\d{1,4}$/.test(loc) && +loc >= 1 && +loc <= 5000 && !el.value) el.value = loc;
      var st = params.get('stack'), s = field('stack');
      if (s && st && !s.value) s.value = st.slice(0, 400);
    }
    prefill();

    form.addEventListener('focusin', function () { if (!started) { started = true; track('form_start', { kind: kind }); } });
    form.addEventListener('input', function (e) {                // fix-as-you-go: an error clears once its field is valid again
      var n = e.target.name;
      if (RULES[n] && e.target.getAttribute('aria-invalid') === 'true' && !RULES[n](e.target.value.trim(), e.target)) setError(n, '');
    });

    function succeed(answer, email) {
      form.hidden = true;
      done.hidden = false;
      var m = done.querySelector('[data-done-msg]'), em = done.querySelector('[data-done-email]');
      if (m) m.textContent = (answer && answer.next_step) || '';
      if (em) em.textContent = email ? 'We will write to ' + email + '.' : '';
      var title = done.querySelector('[data-done-title]');
      if (title) title.focus();
      track('lead_submitted', { kind: kind });
    }
    function fail(fields, why) { track('form_error', { kind: kind, why: why, fields: fields.join(',').slice(0, 200) }); }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      clearAll();
      var v = values(), problems = validate(v), names = Object.keys(problems);
      if (names.length) { showProblems(problems); fail(names, 'client'); return; }

      var body = {
        name: v.name, email: v.email, company: v.company, locations: parseInt(v.locations, 10), message: v.message || null,
        stack: v.stack.split(',').map(function (s) { return s.trim(); }).filter(Boolean),
        consent: true, website: v.website, utm: readUtm(), source_path: entryPoint()
      };
      busy = true; btn.disabled = true; btn.textContent = 'Sending...'; form.setAttribute('aria-busy', 'true');
      var ctl = ('AbortController' in window) ? new AbortController() : null;
      var timer = setTimeout(function () { if (ctl) ctl.abort(); }, TIMEOUT_MS);

      fetch(base + '/leads/' + kind, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: ctl ? ctl.signal : undefined })
        .then(function (r) { return r.json().catch(function () { return null; }).then(function (j) { return { status: r.status, j: j }; }); })
        .then(function (res) {
          if (res.status >= 200 && res.status < 300) { succeed(res.j, v.email); return; }
          if (res.status === 422 && res.j && res.j.errors) { showProblems(res.j.errors, res.j.message); fail(Object.keys(res.j.errors), 'server'); return; }
          if (res.status === 429) { showMessage('Too many requests from your network. Please wait a minute and send it again.'); fail([], 'rate_limited'); return; }
          showMessage('We could not send your request right now. Nothing is lost: your answers are still here, so please try again in a moment.');
          fail([], 'http_' + res.status);
        })
        .catch(function (err) {
          showMessage(err && err.name === 'AbortError' ? 'This is taking longer than usual. Please try again in a moment.' : 'We could not reach the server. Check your connection and try again.');
          fail([], err && err.name === 'AbortError' ? 'timeout' : 'network');
        })
        .then(function () { clearTimeout(timer); busy = false; btn.disabled = false; btn.textContent = label; form.removeAttribute('aria-busy'); });
    });
  });
})();
