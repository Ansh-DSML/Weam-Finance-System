# Design system (Hero v2)

## Colour

| Token | Hex | Use | Contrast note |
|---|---|---|---|
| `--coral` | `#EE3D50` | hero and accent bands | white 3.9:1 and butter 3.3:1: large or bold text only. Wine on coral is 4.7:1 for small text |
| `--coral-deep` | `#C21F37` | text on butter and white buttons | 5.0:1 on butter, 5.9:1 on white |
| `--coral-mid` | `#C92A40` | secondary pill | white text 5.4:1 |
| `--butter` | `#F8EDA0` | primary button, headings on coral, desk | wine on butter 15.3:1 |
| `--white` | `#FFFFFF` | cards, monitor frame | |
| `--wine` | `#2A0A12` | body text, screen | |
| `--blush` | `#FFE9EB` | soft section background | |
| `--flag` | `#FF9FAB` | exception highlight on the dark screen only | wine on flag 9.4:1 |
| `--butter-light` | `#FFF6BF` | hover fill of the book button | coral-deep on it 5.5:1 or better |
| `--coral-dark` | `#A3162D` | hover fill of the book button on light surfaces | white on it 7:1 or better |
| `--wine-soft` | `#4A1624` | hover fill of the pilot button on light surfaces | butter on it 13:1 or better |

All ratios above are asserted by `tests/qa/test_components.py` from the real token values, so this table cannot drift. Real pages are audited in Chrome at 1440, 768 and 390 px: every text node must meet WCAG AA against the colour actually behind it (4.5:1, or 3:1 for text of 24 px, or 18.66 px bold and larger).

## Type

* **Anton** (display): headings, wordmark, pills, big numbers. Always uppercase, `letter-spacing:.01em` (headings) or `.04em` (pills).
* **Montserrat** 500-800 (body): paragraphs, buttons, labels. Body 17 px/1.55.
* Both are self-hosted as woff2 in `assets/fonts` (Latin subset, `font-display: swap`); no request goes to Google. Anton has one weight: never bold it.

## Shape and depth

Pill buttons (`999px`), cards 20 px, tiles 18 px, soft red-tinted shadows (`rgba(110,8,28,.28)`), no hard borders except the outline button and pills.

## Components

* **Surface rule (automatic):** CTAs pick their colours from the surface they sit on. Inside a white, blush or butter band, a panel, card, step or stat they use the *light* colours; elsewhere (coral, wine, header) the *dark-surface* colours. Nobody adds a helper class.
* **Nav links:** white on coral is only 3.9:1, so they are 19 px bold (large text). Do not shrink them.
* **Focus:** every interactive element shows a 3 px ring, wine on light and coral, butter on wine and in the footer. The first tab stop on every page is the skip-to-content link. Tab order equals visual order (no CSS `order`, no positive `tabindex`).
* **Hover:** buttons lift 2 px and use the hover tokens above; the switch and wall pills fill blush; FAQ questions turn coral-deep; linked cards (`.card--link`) lift 3 px. No hover state may lower contrast below AA.
* **Tap targets:** at least 44 px high on buttons, switch, pills, form fields, FAQ rows and card links.
* **Style guide:** `/style-guide/` (draft, noindex, editors only) renders every component on every surface band. A test fails if a component class exists in the stylesheets but has no specimen there.
* **Buttons:** only two meanings. `Book a call` = butter on coral / coral on light. `Request a pilot` = white on coral / wine on light. Outline style exists only in the header (on dark surfaces it switches to butter ink automatically).
* **Pills:** `butter`, `outline`, `white`, `mid`, `wine` (see `hero.css`). Anton 20 px.
* **Cards:** white, 20 px radius, red shadow, Anton kicker numbers in coral.
* **Section bands:** alternate `white`, `blush`, `butter`, `coral`, `wine`. Never two coral bands in a row.

## Motion

Entrance and hero only. No parallax. Everything respects `prefers-reduced-motion`.

## Don't

Add a third CTA, recolour third-party logos, use red text on coral, put real customer numbers in demo UI, or show a connector as live before it is.
