# QA matrix and release checklist (Phase 12)

What was run, in which browser, what only a person can run, and the list that has to be signed before launch.
Updated: 2026-12-12 (Task 12.1). Tasks 12.2 to 12.4 add their own rows to the release checklist at the bottom.

## 1. Browsers: what is automated and what is not

| Browser | Engine | How it is covered | Status |
|---|---|---|---|
| Chrome 159 (desktop, headless) | Blink | the whole `tests/qa` live suite, every journey, 4 viewport widths | AUTOMATED, green |
| Edge 159 (desktop, headless) | Blink | the five journey files in section 2, same tests, `WEAM_CHROME` points at `msedge.exe` | AUTOMATED, green (188 tests) |
| Chrome on Android | Blink | emulated phone viewports (320, 390, 768 wide, touch, mobile metrics) only | HUMAN: a real phone |
| Firefox | Gecko | not installed here; the probe speaks the Chrome DevTools protocol, which Firefox no longer offers | HUMAN |
| Safari (macOS) | WebKit | cannot run on Windows | HUMAN |
| iOS Safari | WebKit | cannot run on Windows | HUMAN: a real iPhone |

Be honest about what the Edge column proves: Edge and Chrome share one engine, so it shows that Edge's own defaults (form controls, autofill, built-in tracking prevention, scrollbars) do not break a journey. It does **not** show that Gecko or WebKit behave the same. Those two engines are the real risk and are the HUMAN rows.

Run the same files in Edge (one file per command, this laptop has 8 GB):

```powershell
$env:WEAM_CHROME = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$env:GATEWAY_URL = "http://localhost:8080"
.\.venv\Scripts\python.exe -m pytest tests/qa/test_forms.py
Remove-Item Env:WEAM_CHROME     # back to Chrome
```

To prove which browser really ran, print `navigator.userAgent` through `scripts/browser_probe.py`: Edge ends with `Edg/159...`.

## 2. Results

| Journey file | Chrome | Edge |
|---|---|---|
| `test_forms.py` (both forms: valid, invalid, server error, offline, double click, keyboard, prefill, UTM) | 41 | 41 |
| `test_calculator_ui.py` (sliders, keyboard, stale answers, failing service, share link, 4 widths) | 33 | 33 |
| `test_integrations_wall.py` (filters, fixtures for live/beta, 404 rules, service down) | 28 | 28 |
| `test_hero.py` (timings, reduced motion, keyboard, 7 widths, phone fold, end-to-end funnel) | 31 | 31 |
| `test_product_pages.py` (six pages, royalty sandbox, csv drop, errors, phone sticky bar) | 55 | 55 |

Edge counts and the Chrome count for `test_forms.py` were run on 2026-12-12. The other four Chrome counts are the last full per-file runs recorded in `PROJECT_MEMORY.md` (Phases 5 to 10); none of those files changed since, except that `test_forms.py` gained two tests today. Everything ran on the one-worker local stack, one file at a time.

## 3. Task 12.1 checklist mapped to tests

| Item | Where it is tested |
|---|---|
| Forms: valid | `test_lead_reaches_the_team_and_the_visitor_within_ten_seconds`, `test_success_replaces_the_form_in_place_and_a_double_click_sends_once` |
| Forms: invalid | `test_empty_submit_lists_every_problem_next_to_its_field_and_sends_nothing`, `test_a_problem_only_the_server_knows_about_is_shown_on_its_field_and_nothing_is_lost` |
| Forms: offline | **new** `test_a_really_dropped_connection_keeps_the_answers_and_the_retry_sends_one_lead` (the browser itself loses the network through `Page.offline()`, then returns; one pair of emails, not two) and the four stubbed failures (network error, 429, 502, 500) |
| Forms: double submit | one browser double click (`...double_click_sends_once`) and one gateway-level duplicate (`test_a_double_submit_through_the_gateway_is_one_lead_and_one_pair_of_emails`) |
| Calculator extremes | `services/calculator/tests/test_calculator.py` (properties over 400 inputs, bounds, rounding), `test_the_large_number_does_not_overflow_its_panel_at_the_extreme_scenario`, `test_hostile_or_odd_links_never_break_the_page` |
| Wall with a service down | `test_when_the_service_is_unreachable_the_last_good_copy_is_used_and_then_a_plain_message`: shows the last good copy, then a plain message, and both buttons are still on the page. This simulates the outage through WordPress's stored state; **killing the real service is Task 12.4** |
| Browser matrix | section 1 above |

## 4. What a person must do (HUMAN)

Run this script on each of Firefox (desktop), Safari (macOS), iOS Safari and Android Chrome. Use the staging site, not the laptop. Write the result in the table.

1. Home page loads; the hero plays once and ends on the connected scene; no text is cut off; both buttons (Book a call, Request a pilot) are visible.
2. Phone only: the menu button opens, every link is reachable with a thumb, no sideways scrolling anywhere.
3. Calculator: drag each slider; the numbers change and stay readable; reload keeps the scenario; the suggested button carries the number of locations into the form.
4. Request a pilot: submit with nothing filled (every problem is listed next to its field); submit a valid request (the thank-you replaces the form; one email arrives).
5. Airplane mode, then submit: a clear message, nothing typed is lost; turn the network back on and send again; exactly one email.
6. Integrations wall: filter by category and by size; no connector claims to be live.
7. Royalty sandbox on `/platform/`: change a figure in the table; the variance updates; Reset restores it.
8. Cookie banner appears; Accept and Decline both close it; "Privacy choices" reopens it.
9. Press Tab through the home page: you can always see where focus is.
10. Zoom the page to 200 percent: nothing overlaps or disappears.

| Browser | Tester | Date | Pass or fail (steps that failed) |
|---|---|---|---|
| Firefox (desktop) | | | |
| Safari (macOS) | | | |
| iOS Safari | | | |
| Android Chrome | | | |

## 5. Release checklist (Phase 12 exit: "all green")

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Offline suite green (ruff, mypy, pytest, php -l, node --check) | DONE | 2026-12-12: 913 passed, 338 skipped |
| 2 | Journey files green in Chrome | DONE | section 2 |
| 3 | Journey files green in Edge | DONE | section 2 |
| 4 | Firefox, Safari, iOS Safari, Android Chrome script run | HUMAN | section 4 |
| 5 | Lighthouse mobile at least 85 home, 90 inner; LCP < 2.0 s, CLS < 0.05, INP < 200 ms | OPEN | Task 12.2 |
| 6 | WCAG 2.2 AA audit and screen-reader pass on hero, forms, calculator | OPEN | Task 12.3 (the screen-reader pass is HUMAN) |
| 7 | 50 concurrent users on calculator and leads; each service killed in turn with a graceful message | OPEN | Task 12.4 |
| 8 | `scripts/check_claims.py --launch` is clean | OPEN | blocked by the open claims in `docs/CLAIMS_REGISTER.md` (HUMAN decisions) |
| 9 | Release checklist signed by a named person | HUMAN | name and date: |
