# Design system (weam|FinanceOS)

The site is a service website for weam.ai, for finance leaders at multi-location brands. It should read like a well-run finance desk: calm, exact, quick to scan, with one memorable moment (the hero) and a quiet page around it.

## Colour

The owner chose six colours and the site uses exactly those, with tints and shades made from them:

`#F9FBFC` (page white), `#FFC90C` (yellow), `#FEDE65` (light yellow), `#B9E0FA` (light blue), `#362C14` (dark brown) and `#E86741` (red).

White and yellow are the main colours. Red and the light blue are the secondary colours. The dark is the owner's **brown**, never black and never navy; it carries the text and the dark bands. The one exception is the footer card, which is the owner's reference black (`--foot`, `#0D0D0D`) because its long-exposure picture needs a true black sky. Everything else is a tone derived from these six so the page stays coherent.

| Name | Hex | Role |
|---|---|---|
| Yellow | `#FFC90C` | the action colour and the big surfaces: the hero, the closing band, the three lead postcards |
| White | `#F9FBFC` and `#FFFFFF` | the page is `#F9FBFC`; cards and inputs are pure white so they read as raised |
| Red | `#E86741` | the thing that needs attention, as a dot, a bar or a border: a royalty gap, an open exception, an error. Never decoration, and never the colour of words (only 3.1:1 on white) |
| Light blue | `#B9E0FA` | chips, timeline bars, the glass plate in the Connect screen and two of the home postcards. **It is no longer a section band anywhere**: the owner found the blue bands cheap, on the home page and on every inner page. The page is cream (below) |
| Brown | `#362C14` | text on light, the dark bands |

**Nothing is purple, black or navy.** A test (`test_the_palette_is_the_owners_six_colours_and_nothing_purple_black_or_navy`) asserts the six hexes, keeps every dark token a brown, keeps yellow, red and blue inside their hue ranges, and fails if any colour in any stylesheet lands between 255 and 345 degrees of hue or if a stylesheet names navy or uses black. (The owner's weam logo has a purple dot and black lettering. It is the owner's brand asset, shown exactly as supplied and never recoloured. The footer's black and its greys are neutrals, so they sit outside the hue test; the footer picture's light is red, white and deeper blue, taken from the owner's reference, and lives in an image, not a stylesheet.)

Token table (every hex below is read back from `tokens.css` by `test_the_design_doc_tokens_match_tokens_css`, so this table cannot drift):

| Token | Hex | Use | Contrast note |
|---|---|---|---|
| `--yellow` | `#FFC90C` | button fill, hero, closing band, lead postcards, chart card | brown on it 8.9:1 |
| `--paper` | `#F9FBFC` | page background, text on dark | on brown 13.3:1 |
| `--white` | `#FFFFFF` | cards, inputs, text on the deep red | on the deep red 5.8:1 |
| `--foot` | `#0D0D0D` | the footer card and the sky of its picture | the one black, by the owner's request |
| `--foot-line` | `#2E2E2E` | the divider between the footer's links and its small print | a line, not text; visible on purpose |
| `--foot-head` | `#FFFFFF` | footer column titles | 19.4:1 on the footer black |
| `--foot-text` | `#FFFFFF` | the sentence under the footer logo | 19.4:1 on the footer black |
| `--foot-fine` | `#E4E4E4` | the copyright line and the privacy-choices link | 15.3:1 on the footer black |
| `--foot-link` | `#D6D6D6` | the footer's links | 13.4:1 on the footer black |
| `--foot-legal` | `#BEBEBE` | the footer's small print | 10.5:1 on the footer black |
| `--red` | `#E86741` | a dot, a bar or a border for a gap, an alert, an error | 3.1:1 on the page, 3.3:1 on white (fine for shapes, not for words) |
| `--red-deep` | `#B8381A` | red as words, and the fill that carries white words | 5.6:1 on the page, 5.8:1 on white, white on it 5.8:1 |
| `--blue` | `#B9E0FA` | the light blue accent: timeline bars, label pills | brown on it 9.9:1 |
| `--cream` | `#FFF8E1` | the home page itself: the colour behind every section that is not a yellow or brown box, and the fallback under the cream gradient `--ez-cream` (`#FFFBEE` at the top to `#FFEFC4` at the foot) | brown on it 12.9:1, 12.0:1 at the warm end; the muted text 5.6:1 or better |
| `--ink` | `#362C14` | text on light, the dark bands (a dark brown) | 13.3:1 on the page, 13.8:1 on white |
| `--ink-deep` | `#271F0E` | footer, the deepest band | page white on it 15.7:1, yellow on it 10.6:1 |
| `--ink-2` | `#463A1E` | raised panel on a brown band | |
| `--ink-3` | `#5B4C2A` | the lightest brown: a line on a brown band, the rim of dark glass | |
| `--gray` | `#E6D9B8` | the rows of a table and the FAQ, and nothing else (see Hairlines) | |
| `--yellow-hover` | `#FEDE65` | hover of the yellow fill (the owner's light yellow) | brown on it 10.4:1 |
| `--gold-deep` | `#7A5900` | yellow as text on a light surface | 6.2:1 on the page, 6.5:1 on white |
| `--yellow-tint` | `#FFE9A0` | wash behind a hovered row, strong enough to show on the cream page | brown on it 11.4:1 |
| `--mist` | `#F6EACB` | a panel one step darker than the cream page | brown on it 11.5:1 |
| `--card` | `#FFFFFF` | a panel one step lighter than the page | brown on it 13.8:1 |
| `--muted` | `#6B5E43` | secondary text on light | 6.1:1 on the page, 6.4:1 on a card |
| `--muted-dark` | `#E8DFC8` | secondary text on brown | 10.4:1 on brown, 12.3:1 on deep |
| `--red-tint` | `#FDECE6` | a gap row, an error box | deep red on it 5.1:1 |

Rules for yellow: it is a fill or a rule. As small text it is allowed only on brown; on a light surface the text colour is `--gold-deep`. The call to action is the yellow fill with brown text on every surface; on a yellow surface (the hero, the closing band) it flips to a brown fill with a light label so it still stands out. Red is used for exactly one idea, "money is missing here", so the eye learns to go to it. Where red must be read as words, or must carry white words, it is the deeper red.

Every ratio is asserted by `tests/qa/test_components.py` from the real token values (about 70 button, link and state pairs, all 4.5:1 or better, and the plain red held to 3:1 as a shape).

## The home page is the footer's world

The footer (a black card over a long-exposure picture of rings of light) set a second palette and a second mood, and the home page, and only the home page, now lives in it. Every other page keeps the owner's six colours above. **The footer itself is untouched: it is its picture on its own, as it always was, with nothing printed on it.**

**The idea.** The page is the footer's black, so the footer is where the page was always going. Nothing competes with the footer's picture: the page is flat and quiet, and its colour comes in as slabs. The page ends in a short run: the marquee (the drum roll), a flat red closing slab with "Book a call", the Sections tiles, then the footer's picture.

* **Colour.** The footer's own black `#0D0D0D` is the page; a card is one step up (`#151515`) with the footer's divider (`#2E2E2E`) as its only line; text is white and the footer's greys; the red ring (`#F0402A`) is the one action colour (a fill that carries black text, 5.1:1; text on the black, 5.1:1); the blue rings are calm and sit on a flat slab or a postcard. **No gradient, no grain, no glow and no shadow on any surface**: depth is a step of black and a line, and the three flat slabs give the page its rhythm (the red gap box, where the problem is; the blue pilot box, where the proof is; the red closing box, where you act). The white things stay white on the black (the logo tiles, the statement slip, the three screens), each reading its own dark text tokens.
* **The hero's background** is a field of small dots on a 34 px grid, drawn on one canvas (`home.js`), not a picture: white at 14 percent, smaller and fainter under the headline and fuller behind the tools; it lights red under the pointer, a pale blue wave crosses it about every 13 seconds, and pressing Connect sends one red ring out from the stage. With reduced motion, or on a page that cannot hold 24 frames a second, it is the plain grid. (The first version was a set of concentric rings with comets; it crossed the text and read as clutter, so it was cut.)
* **Type.** Headlines are the site's grotesque one step heavier and larger (section headlines 40 to 104 px, weight 800, tracking -0.042em). **The marquee is set in Newsreader Display**, a serif made for headlines, upright and italic, regular weight, no outline (an outlined variable font shows its internal contours): the register of the financial press and of an executive's boardroom paper, and the same family of voice as the FinanceOS wordmark's serif. Two small files (`newsreader-display-400.woff2`, `newsreader-display-italic-400.woff2`, 22 KB each, latin, SIL Open Font License, `font-display:swap`), self-hosted and declared in `home.css`, so only this page loads them. The wordmark's Tinos and the grotesque are unchanged.
* **Motion.** Two script loops, no CSS loop. The marquee moves by time (distance = speed times the time since the last frame, so a slow frame never makes it jump): a steady 84 px per second, plus the scroll speed (signed: scrolling up slows a row and then turns it round), starting the moment it is on screen. The dot field draws only while the hero is on screen and the tab is in front. One-time moves: the gap box's three questions each draw their own rule, the slabs land, the three "moves" cards stack and slide over each other, headlines are printed from the top down. The back-to-top button is a black disc with a ring that fills (red, white, blue) as the page is read and glows at the end.
* **How it is applied.** `assets/css/home.css`, loaded on the front page only after `glass.css`, every rule starting with `.home`. One block under `body.home` turns the theme's token names into the footer's world (`--ink` is white, `--yellow` the red ring, `--cream`/`--mist`/`--gray`/`--card` the black and its steps, `--muted` the footer grey), so every component that reads a token follows; then only what a token cannot say is written out.
* **Tests.** `tests/qa/test_home_palette.py` (scope, the footer untouched, no gradient, one line colour, every text and fill pair, the loops, the field, the closing slab, the marquee), the widened guards in `tests/qa/test_finish.py` and `test_components.py`, and `tests/qa/test_fonts.py` (the marquee's serif is self-hosted, licensed, declared with swap and used by the marquee alone).

| Token | Value | Used for | Reads |
|---|---|---|---|
| `--ft-red` | `#F0402A` | the red ring: the action fill, the accent text on black, bullets, bars, the dots under the pointer | ink on it 5.1:1; on the footer black 5.1:1; on a card 4.8:1 |
| `--ft-red-hot` | `#FF6A4D` | hover of the red fill | ink on it 6.9:1 |
| `--ft-red-deep` | `#B62117` | red as a fill that carries white text, and as text inside a white card | white on it 6.5:1; on white 6.5:1 |
| `--ft-red-wash` | `#FDECE6` | a gap row inside the white statement | `--ft-red-deep` on it 5.7:1 |
| `--ft-slab-red` | `#DD2D1D` | the red slabs: the gap box, the closing box and the red postcard | white on it 4.7:1 |
| `--ft-blue` | `#96ACD6` | the pale blue of the outer rings: chart bars, the italic row's ring, the pale wave | ink on it 8.5:1 |
| `--ft-blue-ring` | `#3A5A94` | the blue ring: the pilot slab and the blue postcard | white on it 6.8:1 |
| `--ft-blue-pale` | `#D0DAEE` | the palest ring: small text on a blue surface | on the blue ring 4.9:1 |
| `--ft-blue-deep` | `#1E2E64` | the deepest ring: the deep postcard | white on it 12.9:1 |
| `--ft-raised` | `#151515` | a card on the black page | white on it 18:1; the soft grey 8:1 |
| `--ft-wash` | `#1E1E1E` | the wash behind a hovered row | white on it 16.7:1 |
| `--ft-grey` | `#A9ABB2` | secondary text on the black and on a card; the italic marquee row | on the black 8.5:1 |
| `--ft-page` | `#F3F5FA` | the white things on the black: the postcard, the slip, the tiles | ink on it 17.8:1 |
| `--ft-mist` | `#ECEFF5` | a quiet step inside a white thing | ink on it 16:1 |
| `--ft-line` | `#D3D8E2` | a line inside a white thing | a line, not text |
| `--ft-black-2` | `#25262A` | softer dark text inside a white thing | on white 15:1 |
| `--ft-muted` | `#555B68` | secondary text inside a white thing | on white 6.8:1 |

## Type

One family for the site, and one serif for the wordmark alone. The owner picked **Founders Grotesk** (Klim Type Foundry), a Swiss-style grotesque. It is a paid licence, so it is not in this repository. The site ships **Schibsted Grotesk**, a free grotesque under the SIL Open Font License, as a stand-in:

* `--font: 'Founders Grotesk','Schibsted Grotesk','Helvetica Neue',Arial,system-ui,sans-serif`.
* To switch: buy the licence for web use, put the woff2 in `assets/fonts`, add an `@font-face` for `Founders Grotesk` at the top of `tokens.css`, and it takes over from the first name in the stack. Nothing else changes. A test stops anyone declaring the face without the file.
* One variable file (`schibsted-grotesk-wght.woff2`, about 46 KB, Latin subset, `font-display: swap`) covers weights 400 to 900 and is preloaded. No request goes to Google.
* Body is 17 px on a 1.55 line at weight **450**; anything under 16 px is weight **500**. Nothing is lighter than 400 anywhere (a test scans every stylesheet), because thin letters at a small size break up on a phone. Headings are weight 700 with tight tracking. Figures use tabular numbers so columns line up. No italic, no all-caps labels.
* **Code** (`code`, `kbd`, `samp`, `pre`, `.mono`) is set in `--font-mono` (the system's own monospace) with a **slashed zero** (`font-variant-numeric: slashed-zero` and `font-feature-settings: "zero"`), so a 0 is never taken for an O. It is the only monospace on the site, and today it names the CSV columns of the sandbox.

### The wordmark

`weam|FinanceOS` is set as the owner's **weam logo** (`logos/company/weam.avif`, served as it is, black with a purple dot, never recoloured), a thin gray hairline, and **FinanceOS in Tinos regular** (`--font-serif`, a Times-style face, weight 400, about 18 KB, `OFL-Tinos.txt` ships with it; Times New Roman is the fallback). The owner asked for a proper Times-like serif and no heavy bold, so the wordmark is never bold and the serif is used nowhere else (a test checks both). If the logo file is missing the plain word "weam" in the sans takes its place. The logo is black and is meant for light surfaces: in the dark footer it sits on a small eggshell plate. The purple dot belongs to the owner's own logo; the site palette itself stays purple-free.

## Space, shape and depth

* A 4 px scale (`--s1` to `--s10`). Bands pad 64 px on a phone and grow to 120 px.
* Soft corners: 6 px on chips, 12 px on fields, 22 px on cards, the box radius (`--r-box`, 28 to 56 px) on the hero and the yellow and brown home bands, and a full pill on every button.
* **Concentric corners.** A rounded thing inside a rounded thing shares its corner centre, so the inner radius is the outer radius minus the gap between the two edges. The outer radius is measured at the *outside* of its border, so everything between the two edges counts: `inner = outer - border - padding`. It never goes below half the outer radius, and as the edges move apart it eases (smoothstep) from that floor up to the piece's own full radius (a button's is half its height). Each nested pair in `glass.css` states three numbers (`--cr-o`, `--cr-g`, `--cr-f`) and one rule works the radius out; `tests/qa/test_finish.py` runs the same arithmetic.
* **Hairlines are the exception.** A line around a thing makes the page look boxed in. Things are separated by space and by a soft tinted shadow (`--shadow-card`), not by a 1 px border. A line stays only where it carries meaning: the rows of a table, the dividers between FAQ questions, the brand lockup, a form field (it must be seen to be used), a dashed rule on the royalty slip, the thick yellow rule over a numbered step, and the one near-black divider (`--foot-line`) between the footer's links and its small print, which is in the owner's reference. Cards, tiles, panels, the header and the Sections navigator have none.
* **Shadows are never gray.** A shadow is the colour of the surface it falls on, only deeper: `--sh` holds it as three numbers and every coloured surface sets its own (deep amber on yellow, deep blue on light blue, deep red on red, near-brown on the dark bands, brown on the white page). Shadows are written `rgb(var(--sh) / .3)`; the tokens built from it (`--lg-edge`, `--lg-drop`, `--shadow-lift`, `--shadow-card`) are declared again on every surface in `tokens.css`, because a custom property that names `var()` resolves where it is declared. A test fails on a gray or black shadow.
* **One hue per colour.** Every shade of the yellow stays yellow (hue 38 to 52), every shade of the red stays red, every shade of the blue stays blue, and the neutrals are the brown or the blue-white. A gradient runs between two shades of ONE colour (yellow to light yellow), never across hues, because a blend of yellow and blue passes through a dirty green. A test checks the hue of every colour in every stylesheet.
* **Eased gradients, grain, no glow.** A straight linear ramp has a visible start and end. Every gradient follows a smoothstep curve in nine stops (`--ez-*` between two shades, `--fz-*` and `--lg-*` from a colour to nothing), generated by `scripts/ease_gradients.py` and compared with `tokens.css` by a test. Grain (`--grain`, fine noise in the brown, and `--grain-lit` for dark surfaces) is laid over the hero, the bands and the glass so nothing is smooth and digital. A soft blurred blob of colour behind the content is not used anywhere; the only radial gradient is the small highlight that follows the pointer over glass.
* **Liquid glass** is a translucent eased body, a blur with a boost of saturation, a bright rim on the top and left and a rim in the surface's own colour on the other two, a tinted drop shadow and a frost: the frost veil under the sticky header is a blur masked by an eased fade, so it has no edge. Pieces that move all the time (the seven logos) are glass without the blur, because re-blurring moving pieces every frame is what drops the frame rate. Glass lives only where something floats: the header, the hero, the plan cards and the Sections tiles.
* Buttons are 48 px high or more; other targets are 44 px or more (tested). The main call to action (Book a call) is the biggest thing you can press: 58 px, 64 px in the hero and the bands, with an arrow; the second (Request a pilot) is 56 px and an outline. A button label stays on one line, and on a very narrow phone it wraps evenly and the button grows.
* Full-screen heights use `svh` (the small viewport, so the bottom of the page is not hidden behind a phone's address bar), always with a `vh` line before it for old browsers.
* Nothing scrolls sideways: the page is clipped on the x axis, and the long data tables scroll inside their own focusable box.
* One left edge: headings, text and buttons start on the same line. No page uses the centred closing band (the style guide still shows it as a component).

## Links

Links are decorated, not bare blue text:

* Body links have a yellow underline that thickens on hover and gains a yellow-tint background.
* `.go` is the link for a next step: bold, a yellow bar that grows under the text, and a CSS chevron (the font has no arrow glyph).
* Navigation links have a yellow bar that grows on hover and stays on for the current page.

## Navigation (flat on purpose)

Primary menu, five links, one level: **Up to 100 locations**, **Over 100 locations**, **Services**, **Integrations**, **Security**. No dropdown, no "plans by size" hub in between. The header shows one button, Book a call, below 1360 px (Request a pilot stays in the phone menu and on every page body). The `/solutions/` hub still exists as a URL but is not in the menu. Each plan card on the home page has one link, straight to its plan page.

Each plan page is six bands: hook, the problem beside what you get, three steps, a two-column checklist, questions, and a close. Nothing nests below that.

## Components

* **Surface rule (automatic):** a button picks its colours from the surface it sits on. Only two meanings, never a third call to action.
* **Plan cards:** two separate cards directly under the hero, on the cream page (no box, no band colour) so the page never has two yellow blocks in a row. Each tells a problem, a fix and a result in three short lines and has one link to its own page. Never a table, never tabs. The one that fits `?size=` or the calculator is marked.
* **Plan pages (`plans.css`, `stage.css`, `plan-small.js`, `plan-large.js`, `stage.js`):** the hook band is a yellow plan tag, a very large headline that lands one word at a time, a held beat, then the sentence, the answer as a callout with a yellow bar, and the two buttons, with an animated picture beside it that arrives while the headline is still landing. The picture is drawn in code and replays while it is on screen: a desk window that checks five locations, shows one deposit that is short and gets it approved (up to 100 locations), and forty location tiles checked by a beam with three gaps handed to named owners (over 100). Below it each page is a funnel of three bands, the problem, the fix and the result. The problem lines have a small drawn icon each in a white tile (they replaced the red bullet dots, which looked random). The two pages share no scene and no motion style. Up to 100 locations: a receipt printed on a thermal-paper edge, with a dotted leader drawn by CSS (never typed dots, so it can never run over the card), whose lines print from the top down while eleven more monthly sheets slide out from behind it and the year adds up on an odometer one month at a time; a ring of tools that draws every line between them and then folds into one set of books; a before and after board with one row per change and chips of equal width, so nothing is struck through or uneven. Over 100 locations: a chart of the hours it takes to look at every location by hand against the hours the team has (and how many people that takes, and how many of those hours go to locations with nothing wrong); a list of units that sorts itself worst first; a dial that sweeps to the minutes a location with a gap gets. Red appears only where something is wrong (a disagreeing line, hours nobody has, a gap found). Every scene is finished in the HTML and moves once when first seen; the pictures beside the headlines replay while on screen and stand still, finished, for visitors who ask for reduced motion. Figures appear only inside these scenes, on assumptions the visitor can change and that are registered as claims 46 to 49 (the footer says once that figures are examples, so no scene carries a small-print note).
* **Integrations page (`.jump`, `.cat`, `.icard`, `.dir`):** the connectors are grouped by kind of tool, not shown as a wall. Under the intro, one chip per kind of tool jumps to its block. Each block has a heading with its count, one sentence about what we do with that kind of tool, and two cards in two columns (a logo tile or two letters, the name, the catalogue's own status badge, a short description and three lines with a yellow check). The other connectors of that kind are only counted; a button (shown by script) opens the folded full list on that kind. The full list, with its category buttons and one tile per connector, sits in a `<details>` below, still in the HTML. The badge never says Active: it shows the catalogue's label, so it reads On request until a sync has been seen for real (claims register row 50).
* **Sections navigator:** glass tiles above the footer, straight on the cream page (no box). The **Home** card is first, with a yellow rim.
* **Back to top:** a fixed 48 px yellow square link (`href="#top"`) at the bottom right, lifted clear of the consent banner. It appears after the first screen and works without script.
* **Image spaces (`.slot`):** a box with a fixed aspect ratio that holds the place of a picture. Until a real file exists it shows a plain finished panel. The plan pages no longer use one: their pictures are animated drawings in code (`plan-stage.php`). See `docs/IMAGE_SLOTS.md`.
* **Three moves (`.how`, `.screen`):** the home "How it works" is vertical: three rows, one per step, each beside a computer screen drawn in code (`step-screen.php`: connect, match, assign). The screen swaps sides on every other row. Bars and timelines grow once when first seen; the panel itself does not fade up. Nothing on a screen overlaps (a test measures every label), and none carries a figure or a claim.
* **Service postcards (`.dcard`, `.deck`):** one big postcard per service, in the owner's order. The first three (`dcard--lead`, yellow) are the lead services: spot royalty gaps live and recover what is owed, churn prediction from operational signals, reviews and sales trend (aiming to catch it 90 days earlier), and time-series revenue forecasting. The others each take their own palette colour so the deck is never a run of white cards: light blue, brown, light yellow, deep red, light blue, each with text that passes AA by a wide margin (brown on light blue 9.9:1, paper on brown 13.3:1, brown on light yellow 10.5:1, white on deep red 5.8:1), and they lead with an example figure; the last card, "300+ other capabilities", is brown. There are no numbers on the cards or the nav (the services are a set, not a sequence). Each has the title, one big line, and capabilities on ruled lines. No word is highlighted: the owner asked for highlighting done perfectly or not at all, so it is not done. On a wide, tall screen with motion allowed (1000 x 700 px or more), `deck.js` turns the stack into a scroll deck: one huge card in front and the ones behind it as **empty outlines** (no heading, no number, no text) peeking out 16, 30 and 42 px, so it is plain that another card follows. Plain dot buttons (named for screen readers, no numerals; the current one stretches into a pill) jump to a card. Everywhere else the postcards simply stack.
* **Footer (`.site-footer`):** a black card (`--foot`, `#0D0D0D`) that runs edge to edge (no side margins, no maximum width) with the hero's soft corners on its top edge only: it fills the window on every screen, and its padding, gaps and type (all `clamp()`) and its picture (a fixed 2 to 1 shape, 5 to 4 on a phone) grow with it. On its top third: the weam|FinanceOS lockup and one sentence on the left, three columns of links on the right (white titles, `--foot-link` grey links, Home first). Under one near-black divider: the two small-print lines and the privacy-choices button on the left, the copyright on the right. Under that, a still picture, `assets/img/footer-trails.webp`, drawn by `scripts/make_footer_art.py`: a long exposure of rings of red, white and blue light on black, with a dollar sign of sparks standing in the middle and a tiny figure with a long shadow. The picture's sky is exactly the card's black, so it has no edge, and nothing in it moves (motion caught in a still picture). The greys began as the owner's reference picture, measured, and were then raised at the owner's request (links 13.4 to 1, small print 10.5 to 1; the floor is 10 to 1). The picture's rings have a contrast curve; the dollar sign is exposed on its own plate so it keeps its coloured sparks. It is decoration (empty alt text, lazy, versioned) and makes no claim (claims row 42).
* **Focus:** a 3 px ring, ink on light surfaces (including the yellow ones) and yellow on dark ones.
* **Style guide:** `/style-guide/` (draft, noindex, editors only) renders every component on every band. A test fails if a component class exists in the stylesheets but has no specimen there.

## The hero (before, Connect, after)

A rounded yellow box on the white page (an eased yellow gradient with a pale sheen from the top right and grain: no glow, no drifting blobs), with the stage inside it. The page arrives in order: the box, a held beat with only the box on screen, the headline (slower and from further down than anything else), then the subtitle, the buttons, the four facts one by one and the stage, about two seconds end to end. **Before:** no picture, only the seven tool logos **floating** on the yellow (each on its own slow, different path: they never stop and never move in step), the headline "Every tool tells a different story." and a **Connect your tools** button. **After** (on press): the logos shake and fly to the middle of the stage together, the printed **statement** opens from that point like a lens, the headline becomes "Stop losing royalty you never see." and the statement (a tilted paper slip headed "Royalty statement" with a "Demo data" stamp) builds (three systems that should agree, and the one unit where they do not, in red). There is no picture, no map, no link line, no flash and no grid. The two calls to action are on screen in both states and are never behind an animation. **Connect is a demo control, not a third call to action.**

* The sequence is pure CSS, about 4.9 seconds from the press, and exists only inside `prefers-reduced-motion: no-preference`. A visitor who asked for less motion gets the same two states, swapped at once, and logos that sit still. The only thing that repeats is the logos' slow drift (`t-float`, 6 to 10 seconds a loop, at most 20 px); it pauses while the hero is off screen or the tab is hidden, and pressing Connect scales down slightly (`.96`) under the finger.
* `hero.js` swaps the state, announces the result to screen readers (one polite live region), and dispatches events. `weam:connect-click` fires on every press; `weam:hero-complete` fires once after the first run (or at once under reduced motion). The funnel `hero_view`, `connect_click`, `hero_complete`, `cta_click`, `lead_submit` is described in `docs/ARCHITECTURE.md`.
* The figures are made up and labelled so. They are rows 35 and 36 of `docs/CLAIMS_REGISTER.md`. Full detail: `docs/HERO_V2_SPEC.md`.

## Funnel (home page order)

**The colour of every page.** The page is one cream gradient (`body` in `glass.css`: `--ez-cream` over `--cream`). The hero, the yellow bands and the brown bands are the only coloured surfaces; every other section (cream, paper and white bands, the Sections navigator) has no colour of its own, so the cream runs behind it. On the home page the yellow and brown bands are rounded boxes; on inner pages they stay full width. There is no blue band. Shadows are deep amber and glass rims pale yellow (`--sh`, `--rim` at `:root`), never blue; `--mist` and `--gray` are warm sands, not cool greys.

1. Hero (before, Connect, after) and the two calls to action.
2. Two plan cards on the cream page: pick your size (problem, fix, result).
3. What the gap costs: three figures.
4. How it works in three steps.
5. The services as a deck of big postcards (three leads first), then a "300+ other capabilities" card.
6. Calculator: the visitor's own numbers.
7. The pilot path.
8. Guardrails.
9. Questions, in seven groups.
10. Final call to action, then the footer: the black card with its long-exposure picture.

The owner removed two sections: the "works with the tools you pay for" wall (the connector wall now lives only on `/integrations/`, under the heading "Every connector and where it stands") and the team section (and with it the About page team and its picture). The FAQ answer "Who will we work with?" still describes a senior team; it is claims row 39 and waits for the owner.

## Motion

* Only `transform`, `translate`, `rotate`, `scale`, `opacity`, `clip-path`, `filter` and colour move (the one exception is the position of a hero logo while a mouse is carrying or has just thrown it). No `transition: all`. The one thing that repeats is the hero logos' slow drift.
* **Weight and momentum (`physics.js`).** The owner found the first redesign too static, so the page answers a hand with real physics: one damped-spring solver (mass on a spring, stepped in small slices) and one shared frame loop that runs only while something is moving. Buttons lean toward the pointer when it is near (magnetic, by the individual `translate` property); the hero logos can be picked up with a mouse, thrown, glide, bounce off the stage edges and swing home on a spring (only before Connect; pressing Connect sends them home fast); plan cards and the three monitor screens tilt toward the pointer (`data-tilt`); section headings trail a fast scroll and settle (`data-lag`, `translate` and `rotate`). Springs for small pops (the `--spring` and `--spring-soft` tokens in `tokens.css`, a damped oscillator sampled into `linear()`, with plain easing as the fallback) overshoot by about 12 and 2 percent. Mouse and pen only for the drag, tilt and magnetic effects; nothing in `physics.js` runs with reduced motion, and it stops cleanly if the setting is switched on while the page is open. No library.
* **The pilot journey (`journey.js`).** One authored moment below the calculator, shown once when first seen: a marker travels a winding road through the four pilot stops and changes shape at each (a link, a clock running back, three lines becoming one, a finished report), lighting each stop as it arrives, then offers "Play the journey again". The road is drawn from the measured stop centres, so it works in a row and in a column. Without script every stop is simply lit; with reduced motion the finished journey is shown.
* The hero is the one orchestrated moment, and it answers the visitor's press of Connect. Elsewhere, motion answers an action (opening a question, hovering a link, scrolling the service deck), is a single draw-in when a figure is first seen (the footer chart, the three screens beside "Three moves", the plan page scenes), or is the staged entrance below.
* **Staged entrance (every page, `motion.js` and `glass.css`).** Below the first screen, the headline of every band lands first, further down the page and slower than anything else (46 px over 1.1 s), the sentence under it follows after a held beat, then the blocks arrive one after another (26 px over 0.75 s, at most six steps). The first band of an inner page does the same on load. Bands that play their own motion (the hero, the journey, the service deck, the plan scenes) are left alone. The hidden start state exists only inside `prefers-reduced-motion: no-preference` and only once the script has worked out what to hold; blocks already on screen are never hidden, printing shows everything, and `is-lite` shows everything at once.
* Figures count up once: the numbers in the royalty statement count up from zero as their row appears, and the figures further down the page count up when first seen. The finished figure is always in the page, so without script nothing is half counted.
* **Frame rate.** Nothing is allowed to run below 24 frames a second. Only compositor properties move; moving glass has no blur; and `glass.js` measures the first 100 frames and, if the median frame took longer than 1/24 s, adds `is-lite` to `<html>`: the blur and the endless drift go and the look stays.
* **Groups fade as one.** Pieces that overlap while they fade (the logos meeting in the middle, the nav peek card and its text) are faded as one group (the parent's opacity, with `isolation: isolate`), never piece by piece, so the overlap never shows through.
* **The load stagger** is CSS only and exists only inside `prefers-reduced-motion: no-preference`; content is never hidden without it.
* Every animation is removed for visitors who set reduced motion (a global guard in `base.css`, tested).
* No animation library is loaded.

## Words

* No em dash and no en dash anywhere (a test scans every site file).
* It is a service, so we say "we", "services" and "weam|FinanceOS".
* No durations, prices, percentages or "free" in page text. Claims follow `docs/CLAIMS_REGISTER.md`.
* The catalogue is "300+ other capabilities in our catalogue", a floor, and called a working draft, never "live features".
* No eyebrow labels above headings, no accenting a single word in a headline, no numbered markers unless the content is a real sequence.

## Don't

Add a third call to action (Connect is a demo control, not one), bold the FinanceOS wordmark, use the serif anywhere else, add purple, recolour third-party logos, put real customer numbers in demo UI, show a connector as live before it is, publish a prospect's name, invent a team member's name or photo, or ship Founders Grotesk without a licence.
