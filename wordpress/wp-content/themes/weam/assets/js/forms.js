/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/forms.js
 * DOES: Submits the Book a call and Request a pilot forms to the lead service and shows inline
 *       status.
 * HOLDS: Form serialisation (including UTM params), honeypot field handling, success and error
 *       messages, redirect to the thank-you step.
 */
(function () {
  'use strict';
  var base = (window.WEAM && window.WEAM.apiBase) || '/api/v1';
  var params = new URLSearchParams(location.search);
  var utm = {};
  ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'].forEach(function (k) { if (params.get(k)) utm[k] = params.get(k); });

  document.querySelectorAll('form[data-weam-form]').forEach(function (form) {
    var kind = form.getAttribute('data-weam-form'); // 'book-call' | 'pilot'
    var msg = form.querySelector('.form__msg');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var fd = new FormData(form);
      var body = {
        name: fd.get('name'), email: fd.get('email'), company: fd.get('company'),
        locations: parseInt(fd.get('locations'), 10), message: fd.get('message') || null,
        stack: (fd.get('stack') || '').split(',').map(function (s) { return s.trim(); }).filter(Boolean),
        consent: fd.get('consent') === 'on', website: fd.get('website') || '', utm: utm,
        source_path: location.pathname
      };
      var btn = form.querySelector('button[type=submit]');
      btn.disabled = true; msg.className = 'form__msg'; msg.textContent = 'Sending...';
      fetch(base + '/leads/' + kind, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (res) {
          if (!res.ok) throw new Error((res.j && res.j.detail && typeof res.j.detail === 'string') ? res.j.detail : 'Please check the form and try again.');
          msg.textContent = res.j.next_step;
          form.reset();
          if (window.weamTrack) window.weamTrack('lead_submitted', { kind: kind });
        })
        .catch(function (err) { msg.className = 'form__msg err'; msg.textContent = err.message; })
        .then(function () { btn.disabled = false; });
    });
  });
})();
