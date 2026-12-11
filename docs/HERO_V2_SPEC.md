# Hero v2 specification

Source of truth for visuals: the **Hero v2** board on the design canvas. Production code: `template-parts/hero-connect.php`, `assets/css/hero.css`, `assets/js/hero.js`, data in `inc/hero-data.php`.

## Scene

Coral page, butter desk, white monitor with a dark screen, **24 tool tiles** scattered chaotically on both sides, a title and subtitle above, one button below.

## Stages (one run per page load)

| Stage | Class on `.hero` | Trigger | Time after click | What happens |
|---|---|---|---|---|
| 0 | `a` | page load | n/a | Tiles drop in and float. Screen is dark. Button reads *Connect your tools*, counter `0 of 24 connected` |
| 1 | `a b` | click | 0 ms | Tiles shake left/right (rotate +-5deg, 12 px), button disabled, label *Connecting...* |
| 2 | `a b c` | | 900 ms | Tiles shrink and fly behind the screen, counter ticks up every 38 ms to 24 |
| 3 | `a b c d` | | 1800 ms | Screen lights up (dashboard fades in, butter glow), dollar bills shower once, landed bills settle on the desk, label *Connected* |
| 4 | `a b c d e` | | 2700 ms | Signal pills pop in (100-550 ms stagger) and the button row is replaced by the two CTAs |

**There is no replay.** A browser refresh is the only reset. This was a product decision: the Replay button was removed from the design.

## Responsive

* Scene is a fixed 1440 px canvas scaled by `--k = viewport / 1440` (min 0.5 at 720 px).
* Below 720 px: scale = viewport / 700 so the monitor fills the width, side tiles are clipped, pills hidden, falling bills drawn at 60% size.
* CTA row sits outside the scaled scene so buttons keep full size and tap targets (58 px).
* `--fall` (JS) = hero height + 140 px so bills always exit the bottom.

## Accessibility

* Button is a real `<button>`; counter is `aria-live="polite"`.
* Bills, pills and desk are `aria-hidden`.
* `prefers-reduced-motion`: no shake, no falling bills; the stages still advance so the end state is reached.
* Text on coral: white is 3.9:1, so only large or bold text (title, 20 px / 700 subtitle) uses it; small text uses wine `#2A0A12` (4.7:1). Button text on butter is `#C21F37` (5.0:1).

## Performance budget

CSS animations only (transform and opacity). 36 bills + 24 tiles. No images unless logos exist: each logo <= 10 KB SVG. Target LCP < 2.0 s on mid-range mobile; the hero text is the LCP element.

## Logos

Drop `logos/tools/<slug>.svg` (names in `logos/tools.txt`). Until a file exists the tile shows the tool name. `logos/company/weam.svg` replaces the text wordmark in the header automatically.

## Demo data on the screen

`$2.41M`, `1,284`, `37`, the two feed rows and the question are **demo values** and the screen is labelled `DEMO DATA`. Keep that label.
