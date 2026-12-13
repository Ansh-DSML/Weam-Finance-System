# Conversion strategy and page structure

## 1. The strategy: Leak -> Look -> Lift

Finance leaders do not shop for "accounting software"; they react to **money they cannot see** and fear **ripping out systems**.

| Step | Visitor state | What we show | Psychology |
|---|---|---|---|
| **Leak** | "Is this my problem?" | Hero, leak strip (three plain questions, no figure) | loss aversion, specificity |
| **Look** | "Show me, with my stack." | Connect-your-tools hero moment, two-tier switcher, command cards, wall, calculator | self-segmentation, effort-free proof, curiosity |
| **Lift** | "What do I do next, safely?" | Pilot path, trust pillars, FAQ, two CTAs | risk reversal, commitment ladder |

Every section ends in one of exactly two actions:

* **Book a call**: for people who need to ask how it connects (typically over 100 locations, CFO/VP finance).
* **Request a pilot**: for people ready to see their own variance (typically high calculated leakage).

Both buttons are always visible. The page only changes **which one is emphasised**, using the visitor's size (switcher) and the calculator's `recommended_cta`.

## 2. Home page, section by section

| # | Section | Job | Proof object | Numbers shown | Action |
|---|---|---|---|---|---|
| 1 | Hero v2 | stop the scroll, show the idea | the connect sequence, demo dashboard | 24 tools, `$2.41M` demo | both CTAs after the sequence |
| 2 | Leak strip | make the pain concrete | formula footnote | three questions the brand cannot answer today | scroll |
| 3 | Two tiers | segment by size | two panels | 100 / over 100 | Pilot (small) or Call (large) |
| 4 | Six command cards | explain scope without a module list | KPI per card | `$6,550`, `$42,800`, 140 units, 0% commingling | card links |
| 5 | Integrations wall | kill "will it work with ours" | logos + sync label | N live / M on request | Call |
| 6 | Calculator | personal stake | their own numbers | leakage, hours | Pilot |
| 7 | Pilot path | lower perceived risk | 4 steps | 3-5 locations | both |
| 8 | Trust | answer the AI and audit objection | three pillars | none | none |
| 9 | FAQ | last objections, SEO | JSON-LD | none | none |
| 10 | Final CTA | close | both paths | none | both |

## 3. Navigation

Left: wordmark. Centre (inner pages only, 4 links): **Platform | Solutions by scale | Integrations | Security and audit**. Right (always): **Book a call**, **Request a pilot**.
The landing page keeps the minimal header (wordmark + two buttons) so the hero is the only thing to look at.

## 4. Sub-page anatomy (every command-card page)

1. Live sandbox (demo data, editable)
2. Before Weam vs With Weam (one concrete contrast)
3. Feature matrix filterable by tier (100 or fewer = native system, over 100 = overlay)
4. Sticky bar with both CTAs

## 5. How the other AI's structure was merged

The other structure (attached as `attachment.txt`) is strong on section content. We adopted most of it and changed the parts that conflict with the approved Hero v2 or with honesty rules.

| Item in their structure | Decision | Why |
|---|---|---|
| Funnel TOFU / MOFU / BOFU with loss aversion, no-rip-and-replace, audit-ready close | **Adopted** (renamed Leak / Look / Lift) | Same logic, matches our evidence |
| Nav: Platform, Solutions by Scale, Integrations, Security and Audit | **Adopted** | Clear, four links |
| Dark obsidian canvas with lime accents | **Replaced** by Hero v2 coral / butter / white | Your decision: landing must look like Hero v2 |
| Replace dollar shower with glass tiles | **Kept our dollar shower**, once, after the user clicks | Your original brief; the risk of looking cartoonish is reduced by the single 2-second shower and clean illustrated bills. Keep the glass-tile idea as an A/B variant |
| Live status pill "324 capabilities" in the nav | **Dropped** | Unverifiable number, adds clutter |
| Primary CTA = Pilot, secondary = Strategy Call | **Adapted**: both always visible, emphasis follows size and calculator | Different visitors need different first steps |
| "Excel trap" stat strip | **Adopted** with footnotes | Numbers are illustrative until verified |
| Two-tier switcher (100 or fewer / over 100) | **Adopted** | Matches the pitch |
| Six productised command cards with widgets | **Adopted** (card content in `content-data.php`) | Replaces a 23-module list |
| Connector wall with sync status | **Adopted** with a rule: only live connectors show a sync mode | "70+ connectors" is not claimed; 33 listed, all `planned` |
| Calculator with sliders (locations, revenue, close time) | **Adopted**, plus royalty rate slider | Leakage formula needs the rate |
| Trust pillars | **Adopted**; "SOC-aligned controls" **removed** until true | Cannot claim unaudited standards |
| "24-36 months backfill", "14 days to variance report", "~110 hrs per quarter" | **Moved to claims register** | Need delivery confirmation |
| JetBrains Mono for numbers | **Replaced** by Anton for display, system mono in the calculator | Fewer fonts |
| Footer dual-path banner | **Adopted** | |

## 6. Rules for copy

Plain words; one number per sentence; say "demo data" wherever numbers are not real; never use a competitor's or vendor's logo to imply a partnership; never claim a certification, a connector or a result we cannot show.
