# Hero specification (before, Connect, after)

FILE: docs/HERO_V2_SPEC.md
DOES: Says what the home hero is, how it moves, how it behaves for every kind of visitor, and how it is tested.
HOLDS: The concept, the two states, the sequence timings, the events, the accessibility rules, the responsive rules, and the acceptance checklist.

Production code: `template-parts/hero-connect.php`, `assets/css/hero.css` (plus `hero-nojs.css` inside a noscript tag), `assets/js/hero.js`, data in `inc/hero-data.php`. There is no picture (the owner removed the illustration of the tired finance manager). This replaces the earlier "statement only" hero (a Replay button) and, before it, the animated PC scene.

## Concept

The product's one idea is that a finance team sees several systems that should agree and finds the place where they do not. The hero tells it as a **before and an after**, and the visitor makes the change happen.

* **Before (first paint).** No picture: only seven tool logos (ServiceTitan, QuickBooks, Xero, Sage Intacct, NetSuite, Housecall Pro, Jobber) floating on the yellow field, scattered so they look random, each tilted a little and a slightly different size. The headline: "Every tool tells a different story." The seven logos are large and scattered so that no two can touch, and with a mouse any of them can be picked up and thrown (see `physics.js`). A **Connect your tools** button sits under the stage.
* **After (on press).** The logos shake, then fly to the middle of the stage together, the royalty statement opens from that point like a lens, and the headline becomes "Stop losing royalty you never see." The button becomes **See it before**, which plays the way back.

Connect is a demo control. It is not a third call to action: the two real calls to action (Book a call, Request a pilot) are in the page flow from the first paint in both states.

Layout at 1440 px: a yellow field with a pale sun rising behind the stage (no grid, no map, no link line). Left column: the headline (before or after), one sentence, the two calls to action, three facts. Right column: the stage (the floating logos over the statement) and the button row.

## The statement (demo data, always labelled)

| Part | Content |
|---|---|
| Title bar | "Royalty statement" and a "Demo data" stamp |
| Source chips | The same seven tools (a logo if one exists, otherwise the name) |
| Table | Unit 12: reported, recorded and deposited all $92,400, Matched. Unit 41: reported $184,200, recorded $196,850, deposited $196,850, Gap. Unit 77: all $148,650, Matched. |
| Flag bar | "$12,650 unreported at Unit 41." and "Royalty owed at 6%: $759. Sent to its owner." |
| Caption | "Reported by the franchisee, recorded in the job system, deposited at the bank. Made-up figures." |

The Unit 41 figures come from `weam_demo_match()`; the arithmetic is 196,850 - 184,200 = 12,650 and 6 percent of that is 759. Rows 35 and 36 of `docs/CLAIMS_REGISTER.md` record them as demo data. The floating logos and the line "Every tool tells a different story." make no claim about any customer.

## Sequence (pure CSS, timings from the press of Connect)

| Time | What happens |
|---|---|
| 0.0 to 0.5 s | The logos shake and ring in brown. |
| 0.6 to 1.8 s | The logos fly to the middle of the stage together and fade into it. |
| 1.0 to 1.6 s | The old headline lifts away; at 1.5 s the new one rises. |
| 1.3 to 2.4 s | The statement opens from the middle like a lens (a circular clip-path), where the logos met. |
| 1.5 to 4.9 s | The statement builds: chips, three rows with a scan line, a hand-drawn red ring round the Unit 41 gap, then the flag bar. |

"See it before" reverses it in about 1.5 s. Before the press, and on the way back, the logos **float**: each one drifts on its own slow path (6 to 10 s a loop, at most 20 px, a different speed and start point for every logo, so they never move in step). That drift is the only thing that repeats, it exists only for visitors who allow motion, and it pauses while the hero is off screen or the browser tab is hidden (`hero.js` sets `is-paused`). Pressing Connect or See it before scales down slightly under the finger (`.96`).

The animations exist only inside `@media (prefers-reduced-motion: no-preference)` and move only transform, translate, rotate, scale, opacity, colour and clip-path. No layout property is animated. A visitor who asked for less motion gets the same states, swapped at once.

## Script

`hero.js` adds no content and hides nothing. It pauses the drift out of sight, and it swaps the state classes (`is-before`, `is-after`, and `is-back` for the short way home), restarts the statement run, changes the button label, announces to a single polite live region, and dispatches two events:

* `weam:connect-click`: on every press of Connect (and of See it before). This is the original meaning of the event, so the funnel report and `tracking.js` need no change.
* `weam:hero-complete`: once, when the first run ends (at once under reduced motion).

The button uses `aria-disabled` while it works (not `disabled`), so keyboard focus is never lost, and a second press is ignored.

Without script, a `<noscript>` stylesheet (`hero-nojs.css`) shows the finished after state, so nobody is left with a button that does nothing.

## Accessibility

* The statement is a real `<table>` with a caption and column and row headers. The sun and the floating logos are `aria-hidden`; there is no picture to describe.
* One polite live region says "Connecting your tools.", then "Demo result: Unit 41 has a gap of $12,650. At a 6 percent royalty, $759 is owed. The exception goes to its owner.", and on the way back "Back to the before."
* Connect is a real `<button>`. The two calls to action are links in the page flow, before the stage, first in tab order after the header.
* Text on the yellow field: the subtitle is 18 px or larger and 8.9:1 (brown on yellow); all pairs are asserted in `test_components.py`.

## Responsive

* Two columns above 960 px, one below. The logos are placed in container units (`cqw`, `cqh`), so they meet in the middle at every width.
* The statement stays a table with fixed layout; at 520 px or less its type drops to 13 px, so nothing scrolls sideways.
* Both calls to action are 48 px high and inside the first screen of a phone (390 x 844).

## Performance

CSS only, and no hero image to download: the first paint is the headline, the seven small logo files and the preloaded fonts. The drift is seven compositor-only animations that pause out of sight. No animation library, no layout animation.

## Acceptance checklist

Automated = asserted by `tests/qa/test_hero.py` (static checks always; live checks with the stack up and `GATEWAY_URL=http://localhost:8080`). Human = needs a person or a device.

- [x] Seven distinct tools scattered on the stage, none touching, three units, exactly one gap; arithmetic and the claims register agree (automated)
- [x] One h1 with a short line for each state, one polite live region, a real table, the sun hidden from screen readers, calls to action in the page flow before the stage (automated)
- [x] There is no picture, map, ring or grid; the logos are decoration (automated)
- [x] Animations only inside the no-preference query, nothing infinite, no layout property animated, the button waits as long as the last step (automated)
- [x] Script: one click handler, one run at a time, `aria-disabled`, both events, nothing hidden (automated)
- [x] A noscript stylesheet shows the after state (automated)
- [x] Reduced motion swaps at once (automated, live); Connect cannot be pressed twice and See it before plays the way back (live)
- [x] Keyboard reaches Book a call, Request a pilot and Connect without a trap (live)
- [x] No sideways scroll at 320, 390, 720, 768, 1024, 1280, 1440 px; contrast passes (live)
- [x] Events carry one anonymous session id and are counted by the funnel report (automated, end to end, live)
- [ ] Watch the whole sequence at 1440, 1280, 1024, 768 and 390 px: do the logos meet in the middle and does the lens open from where they meet? (HUMAN: no browser was available when it was built, so it has not been seen by eye)
- [ ] One real iPhone and one mid-range Android (HUMAN)
- [ ] Manual screen-reader pass with NVDA or VoiceOver (HUMAN)
- [ ] Lighthouse mobile performance of 85 or more on `/` (Task 12.2)

## Funnel and events


`hero_view` (hero at least half visible, once) -> `connect_click` -> `hero_complete` -> `cta_click` -> `lead_submitted`. Each event carries `sid`, a random 24-character id kept in `sessionStorage` for the tab (not a cookie, not an identity). A session counts at a step only if it also did every earlier step (`GET /api/v1/leads/admin/funnel?days=7`, internal key). Event names are an allow-list in `services/lead/lead_service/schemas.py`. Gate analytics behind the consent decision when Task 10.3 lands.
