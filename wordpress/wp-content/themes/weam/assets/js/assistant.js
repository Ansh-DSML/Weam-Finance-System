/*
 * FILE: wordpress/wp-content/themes/weam/assets/js/assistant.js
 * DOES: The Ask FinanceOS widget: suggested questions, a typed question, the answer with its citations, and plain messages when something goes wrong.
 * HOLDS: One question at a time (the buttons wait while one is being answered, with a visible "Working on it..." note), a 3 to 500 character check before anything is sent, a 15 second limit per request, answers and
 *       citations written with textContent only, the conversation kept in the page and nowhere else (no storage), the last ten exchanges, focus left in the input so a keyboard
 *       user can keep typing, and one assistant_question event per question carrying only the intent, the mode and where the question came from (never its text).
 */
(function () {
  'use strict';
  var root = document.querySelector('[data-weam-assistant]');
  if (!root) return;
  var base = (window.WEAM && window.WEAM.apiBase) || '/api/v1';
  var log = root.querySelector('[data-ask-log]');
  var status = root.querySelector('[data-ask-status]');
  var form = root.querySelector('[data-ask-form]');
  var input = form.querySelector('input[name=question]');
  var send = form.querySelector('.ask__send');
  var chips = [].slice.call(root.querySelectorAll('[data-ask-q]'));
  var pending = false, MAX_EXCHANGES = 10, LIMIT_MS = 15000;

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
  function say(text) { status.textContent = text; status.classList.remove('is-busy'); status.classList.toggle('is-error', !!text); }
  function working() { status.textContent = 'Working on it...'; status.classList.remove('is-error'); status.classList.add('is-busy'); }
  function busy(on) {
    pending = on;
    root.setAttribute('aria-busy', String(on));
    send.disabled = on;
    chips.forEach(function (c) { c.disabled = on; });
  }

  function problem(code) {
    if (code === 429) return 'That is a lot of questions in a short time. Please wait a minute and try again.';
    if (code === 413 || code === 422) return 'Please ask in 3 to 500 characters.';
    return 'Ask FinanceOS is unavailable right now. Please try again.';
  }

  function render(question, j) {
    var a = el('article', 'ask__a' + (j.mode === 'guarded' ? ' ask__a--refused' : ''));
    a.appendChild(el('p', 'ask__q', 'You asked: ' + question));
    a.appendChild(el('p', 'ask__text', j.answer));
    if (j.citations && j.citations.length) {
      var ul = el('ul', 'ask__cites');
      ul.setAttribute('aria-label', 'Based on');
      j.citations.slice(0, 8).forEach(function (c) {
        var li = el('li');
        li.appendChild(el('strong', null, c.label));
        li.appendChild(el('span', 'ask__ref', c.ref));
        ul.appendChild(li);
      });
      a.appendChild(el('p', 'ask__based', 'Based on'));
      a.appendChild(ul);
    }
    log.appendChild(a);
    while (log.children.length > MAX_EXCHANGES) log.removeChild(log.firstChild);
    log.scrollTop = log.scrollHeight;
  }

  function ask(question, source) {
    question = question.replace(/\s+/g, ' ').trim();
    if (pending) return;
    if (question.length < 3 || question.length > 500) {
      input.setAttribute('aria-invalid', 'true');
      say('Please ask in 3 to 500 characters.');
      input.focus();
      return;
    }
    input.removeAttribute('aria-invalid');
    say('');
    busy(true);
    working();
    var ctl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, LIMIT_MS);
    fetch(base + '/assistant/ask', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: question }), signal: ctl ? ctl.signal : undefined
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j && typeof j.answer === 'string' && j.answer ? j : Promise.reject({ status: r.ok ? 0 : r.status }); });
    }).then(function (j) {
      say('');
      render(question, j);
      input.value = '';
      if (window.weamTrack) window.weamTrack('assistant_question', { intent: String(j.intent || '').slice(0, 40), mode: String(j.mode || '').slice(0, 10), source: source });
    }, function (e) {
      say(problem(e && e.status));
    }).then(function () {
      clearTimeout(timer);
      busy(false);
      if (source === 'typed') input.focus();
    });
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); ask(input.value, 'typed'); });
  chips.forEach(function (c) { c.addEventListener('click', function () { ask(c.getAttribute('data-ask-q') || '', 'suggested'); }); });
  input.addEventListener('input', function () { if (input.getAttribute('aria-invalid')) { input.removeAttribute('aria-invalid'); say(''); } });
})();
