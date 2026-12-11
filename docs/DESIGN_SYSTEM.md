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
| `--flag` | `#FF9FAB` | exception highlight on the dark screen only | |

## Type

* **Anton** (display): headings, wordmark, pills, big numbers. Always uppercase, `letter-spacing:.01em` (headings) or `.04em` (pills).
* **Montserrat** 500-800 (body): paragraphs, buttons, labels. Body 17 px/1.55.
* Self-host both as woff2 in `assets/fonts` before launch.

## Shape and depth

Pill buttons (`999px`), cards 20 px, tiles 18 px, soft red-tinted shadows (`rgba(110,8,28,.28)`), no hard borders except the outline button and pills.

## Components

* **Buttons:** only two meanings. `Book a call` = butter on coral / coral on light. `Request a pilot` = white on coral / wine on light. Outline style exists only in the header.
* **Pills:** `butter`, `outline`, `white`, `mid`, `wine` (see `hero.css`). Anton 20 px.
* **Cards:** white, 20 px radius, red shadow, Anton kicker numbers in coral.
* **Section bands:** alternate `white`, `blush`, `butter`, `coral`, `wine`. Never two coral bands in a row.

## Motion

Entrance and hero only. No parallax. Everything respects `prefers-reduced-motion`.

## Don't

Add a third CTA, recolour third-party logos, use red text on coral, put real customer numbers in demo UI, or show a connector as live before it is.
