# File guide

Every folder and file, what it **does** and what it **holds**. Code files also carry the same description in a header comment (JSON, Markdown and HTML files are described only here).

## (root)

### `(project root)`

| File | What it does | What it holds |
|---|---|---|
| `.editorconfig` | Keeps indentation and line endings consistent across editors. | Rules for py, php, js, css, yml, md. |
| `.env.example` | Template of every environment variable the stack reads. Copy to .env and fill in. | Database credentials, shared secrets, SMTP/Slack, optional AI key, gateway URL. No real secrets. |
| `.gitignore` | Tells git which files never to commit. | Secrets and environments (only `.env.example` is kept), Python virtualenv and tool caches, databases and runtime state, backups, WordPress uploads and caches, editor and OS junk including OneDrive files. |
| `LICENSE` | The licence the code is released under. | The MIT License text and the copyright line. |
| `README.md` | Front door of the repository: what this is, how it is built and how a visit flows through it. | Architecture and flow diagrams (plain text in code blocks, so they show in every viewer), the service table, the gateway limits and caches, security and data ownership, repository layout, how to run it with and without Docker, testing, CI, project status with what needs a person, and an index of the docs. |
| `vercel.json` | Tells Vercel not to build this repository from git pushes. | One setting, `git.deploymentEnabled: false`. This stack needs PHP, MySQL, six Python services, Postgres and nginx, which Vercel cannot run, so its automatic FastAPI build always failed and put a red mark on every commit. Delete this file only if the project is moved to a host that can run the stack. |
| `docker-compose.yml` | Runs the whole stack locally: gateway, WordPress, databases, six services and a mail catcher. | Service definitions, networks, volumes and health checks. WordPress at http://localhost:8080, Mailhog at http://localhost:8025. |
| `pyproject.toml` | Central configuration for pytest, ruff and mypy. | pytest paths (puts every service on the import path), ruff rules and line length, mypy basics. |
| `requirements.txt` | Lists every Python package the project needs, with tested minimum versions. | Runtime libraries for the microservices (FastAPI, SQLAlchemy, pandas...) and the dev tools (pytest, ruff, mypy). One file feeds both the local virtual environment and the Docker images. |
| `PROJECT_MEMORY.md` | Living memory of the project: ground rules, environment, libraries, architecture, task board and per-task log (what was built, tested, stress-tested). | Everything a new session needs to continue the work without re-reading the whole repo. Updated after every task. |
| `.gitattributes` | Normalises line endings so Windows, Docker and CI agree. | text=auto globally, LF forced for .sh/.conf/.sql, binary markers for fonts and images. |
| `conftest.py` | Makes every test hermetic: no developer .env file can change a test result. | Sets WEAM_ENV_FILE to empty before any service settings module is imported. |

## docs

*All project documentation.*

### `docs`

*All project documentation.*

| File | What it does | What it holds |
|---|---|---|
| `API_CONTRACTS.md` | Lists every HTTP endpoint with example requests and responses so front end and services stay in agreement. | Leads, calculator, integrations, reconciliation, assistant, notify, plus error shape and conventions. |
| `ARCHITECTURE.md` | Explains how WordPress, the gateway and the microservices fit together, and why. | Topology diagram, request flows, data ownership, security model, connection map, scaling rules. |
| `CLAIMS_REGISTER.md` | Every number, claim and logo on the site that needs evidence or a label before launch. | A table with the claim, where it appears, its current status, what evidence is needed, and a suggested wording if it cannot be proven. |
| `CONVERSION_STRATEGY.md` | Explains the funnel psychology and the page-by-page structure, and how the other AI's structure was merged with ours. | Strategy (Leak, Look, Lift), CTA rules, merged section list with numbers, sub-page anatomy, a decision table of what was adopted or changed and why. |
| `DESIGN_SYSTEM.md` | Records the design tokens and component rules used by the theme. | Palette with contrast notes, fonts, spacing/shape, button and pill rules, motion rules, do/don't list. |
| `ENV_VARIABLES.md` | Describes every environment variable: meaning, default, which service reads it, secret or not. | One table of all variables grouped by area, plus rules for handling secrets. |
| `EXECUTION_PLAN.md` | The full build plan: 14 phases broken into tasks, subtasks and checklists, with variables and connections for each task. | Phase goals and exit criteria, 40+ tasks with owners and sizes, a variable inventory, a release checklist and a risk table. |
| `FILE_GUIDE.md` | Documents every folder and every file in the project: what it does and what it holds. | Generated table grouped by folder. Regenerate with the project generator whenever files are added. |
| `HERO_V2_SPEC.md` | Specification of the landing hero (before, Connect, after) so design, front-end and QA agree on behaviour. | The two states and the sequence with timings, the Connect and "See it before" button, responsive rules, accessibility, the no-script and reduced-motion behaviour, performance budget. |
| `IMAGE_SLOTS.md` | Tells the owner which picture goes in which image space, its size, and which motion it gets. | One table of the two spaces (each shows a drawing until a real file is supplied), the motion recipes, the picture rules, and how to add one. |
| `REDESIGN_SKILL_REVIEW.md` | Records how the downloaded design skills were reviewed for the weam\|FinanceOS redesign and which advice was used or refused. | Skills used, skills not used and why, the safety findings, the design decisions each one produced. |
| `SKILLS_PLAYBOOK.md` | Maps your list of Claude Code website skills onto the phases of this project so you know which to run when. | A phase-by-phase table of skills, the order to run them, and the ones to avoid because they would fight this architecture. |
| `CONTRIBUTING.md` | How to branch, commit and open a pull request in this repo. | Branch prefixes (feat, fix, content, chore), local quality commands, the tested documentation rules, ownership. |
| `STRESS_TESTS.md` | Register of the 'what if 100,000 people open the site' reviews: traffic model, method, measurements and fixes per task. | Traffic assumptions, how to run loadtest.py, results tables, bugs found by load, open items. |
| `LOGO_PERMISSIONS.csv` | Register of permission to show each third-party logo (and Weam's own). | One row per file in logos/tools.txt: status, source URL, licence or brand rule, date checked, approver. A logo file may only exist when its row is 'approved'. |
| `CAPACITY_PLAN.md` | Sizing and failure behaviour for the 100,000-visitor brief. | Request budget per layer, origin load, instance counts, the real-client-IP launch blocker, failure table. |
| `LEAD_PIPELINE.md` | How a lead travels from the form to the team, the states of a notification, the rules, the operations commands and what needs a human. | Flow diagram, notify_status table, two entry routes and the signing decision, runbook commands, human to-do list. |
| `CALCULATOR_ASSUMPTIONS.md` | The calculator's formula, the range decision and the sign-off table for each assumption. | Formula, decision to show a range, assumption table with evidence and owner, the human checklist. |
| `INTEGRATION_STATUS.md` | Generated one-page status of every connector and how a connector moves from planned to live. | Totals, the promotion steps, a table of all connectors with their shown status, verification date and evidence. |
| `PAGE_BRIEFS.md` | One brief per page of the sitemap (Task 9.1): the page's job, reader, what it may and must not say, links in and out, and the facts a human must supply. | A table covering home, platform, solutions, integrations, security, pilot, book a call, case studies, about, privacy and terms, and the rules every page follows. |
| `SEO_BASELINE.md` | The recorded starting scores of the search and AI-search checks (Task 10 baseline), with what the checks cannot see and the monthly questions to ask AI answer engines. | Average page score, per-page misses, site checks, the HUMAN follow-ups (Search Console, AI answers, Core Web Vitals). |
| `SECURITY.md` | The security runbook (Phase 11): what protects the site, the Content-Security-Policy table and how to change it safely, sign-in and admin rules, backups and the restore drill, the weekly review, privacy, and what only a person can do. | A layer-by-layer table with the test for each, the policy directives, the admin allow-list and launch blockers, the daily backup and drill log, the weekly checklist, rotation steps, and the HUMAN list. |
| `QA_MATRIX.md` | Which browsers and journeys are tested, which only a person can test, and the release checklist the launch is signed against (Phase 12). | Browser table (Chrome and Edge automated; Firefox, Safari, iOS, Android HUMAN), per-file results, the Task 12.1 checklist mapped to tests, the ten-step manual script, a sign-off table and the release checklist with status per item. |

### `docs/adr`

*Architecture decision records: why big choices were made.*

| File | What it does | What it holds |
|---|---|---|
| `0001-wordpress-plus-microservices.md` | Records the decision to use WordPress for content and Python microservices for logic. | Context, decision, alternatives considered, consequences. |

## logos

*Source of truth for all logos. Add files here; scripts/sync-logos.ps1 (or the Docker bind mount) delivers them to the theme.*

### `logos`

*Source of truth for all logos. Add files here; scripts/sync-logos.ps1 (or the Docker bind mount) delivers them to the theme.*

| File | What it does | What it holds |
|---|---|---|
| `tools.txt` | Checklist of every tool logo file to drop into logos/tools/, with the exact file name each one must have. | 33 lines: file name | tool | category | whether it appears as a tile in the home hero. Hero tiles are listed first. |

### `logos/company`

*Weam's own logo (weam.avif).*

| File | What it does | What it holds |
|---|---|---|
| `.gitkeep` | Keeps the company folder in git. | Nothing. |
| `weam.avif` | Weam's own logo, shown in the header and footer wordmark. | The owner's file: a black wordmark with a purple dot on a transparent background, for light surfaces only. Copied into the theme by `scripts/sync-logos.ps1`. |

### `logos/tools`

*Third-party tool logos (QuickBooks, ServiceTitan...). Empty until you add files; the site shows text labels meanwhile.*

| File | What it does | What it holds |
|---|---|---|
| `.gitkeep` | Keeps the tools folder in git while it is empty. | Nothing. Put tool logo files here (names in ../tools.txt). |

## wordpress

*Everything WordPress: the wp-content tree that is mounted into the container.*

### `wordpress/wp-content/mu-plugins`

| File | What it does | What it holds |
|---|---|---|
| `weam-hardening.php` | Must-use plugin that applies baseline WordPress hardening that cannot be switched off from wp-admin. | Disables XML-RPC, file editing and application passwords, forces HTTPS for sign-in and admin on a production site, hides the WP version, keeps the list of user names private (REST users route, ?author=N, author sitemap), gives the same message for a wrong user and a wrong password, takes minor core security updates automatically while leaving plugin and theme updates to the weekly review, and adds the frame header for WordPress's own pages (the gateway owns the other security headers). |

### `wordpress/wp-content/plugins/weam-core`

| File | What it does | What it holds |
|---|---|---|
| `uninstall.php` | Runs when the plugin is deleted: removes its stored options. | delete_option('weam_settings'). |
| `weam-core.php` | Plugin bootstrap: loads the plugin classes and registers them on WordPress hooks. | Plugin header, version constant, autoload of includes/*.php and the init sequence (settings, post types, shortcodes, REST proxy, schema). |

### `wordpress/wp-content/plugins/weam-core/includes`

*Plugin classes, one per file.*

| File | What it does | What it holds |
|---|---|---|
| `class-weam-cpt.php` | Registers custom post types so marketing content is edited in wp-admin instead of in PHP files, and the edit screens for their fields. | weam_integration (per-connector pages under /integrations/<slug>/), weam_module (command cards, product pages under /platform/<slug>/), weam_faq (private: shown on pages, never its own URL), weam_case_study (/case-studies/). Meta boxes for card KPI, modules, bullet list and link; each save checks nonce, capability and sanitises. The /platform/ and /integrations/ URLs belong to ordinary pages, so those two types have no archive (an archive on the same slug would hijack the page). Connector pages also carry the "verified on" date: without a real, past date the page is not public (verified_on(), integration_facts()). Case studies work the same way: without the date the customer gave written permission (approved_on()) the story is not listed and its address is a 404, so nothing anonymous or invented can be published by accident. |
| `class-weam-rest-proxy.php` | Signs form requests with HMAC and forwards them to the lead service's signed route. | POST /wp-json/weam/v1/lead/{kind}; fails closed without a secret; 20 KB cap. |
| `class-weam-schema.php` | Prints structured data (JSON-LD) in the page head for search engines and AI answer engines. | Organization on every page (with a contact point only when a contact email is set) and WebSite on the home page; BreadcrumbList on inner pages, product pages, case studies and connector pages; SoftwareApplication on /platform/, on each product page and on a public connector page. Nothing is marked up that the page does not show: no price, rating or review. emit() is the one place that encodes, with < > & escaped so a stray "</script>" in an editor's text can never break out of the tag. breadcrumbs() is shared by every page type with a trail. |
| `class-weam-settings.php` | Adds Settings > Weam in wp-admin and stores gateway URL, shared secret and feature switches. | Options gateway URL, HMAC secret, booking link and the assistant switch, read through Weam_Settings::get(). Secrets can also come from environment variables (preferred). |
| `class-weam-shortcodes.php` | Provides [weam_calculator] and [weam_lead_form type="pilot|book-call"] so editors can place them in any page. | Two shortcode callbacks that render the same markup as the theme template parts. |
| `class-weam-seo.php` | Gives every public page its own search title and meta description (Task 9.1) and keeps thin pages out of search. | An editor override per page (title and description meta box on pages, command cards, connectors and case studies), the default from the `weam_seo_defaults` filter (the theme's words), a safe fallback built from the page itself, the `<title>` and `<meta name="description">` output, one canonical link (without query strings), Open Graph and Twitter cards with the 1200x630 picture, the icon, and `noindex` for the 404 page, search results and the case-study list while it has no approved story. robots.txt, the sitemap and llms.txt are in Weam_Discovery. |
| `class-weam-discovery.php` | Helps search engines and AI answer engines find the right pages and skip the wrong ones (Tasks 10.1 and 10.3): robots.txt, the XML sitemap and /llms.txt. | robots.txt rules (private areas closed to everyone, AI crawlers allowed, limited to answer engines, or closed, by Settings > Weam "AI crawlers"), the WordPress sitemap trimmed to what is public (no users, no taxonomies, no posts; connectors only when verified, case studies only when approved), and /llms.txt built from the same titles and descriptions the pages use, so it can never list a page that is hidden or say something a page does not. |
| `class-weam-security.php` | Sends the Content-Security-Policy for the public site (Task 11.1): the browser runs only our own scripts and styles, so a stray injected script has nowhere to run. | The policy as one list of directives (policy()), built per request because two parts depend on Settings: the Google Analytics hosts (only when an id is set) and the booking page host (only when a booking link is set). A mode - off, report (Content-Security-Policy-Report-Only) or enforce - from Settings > Weam or WEAM_CSP_MODE, default enforce. Never sent to signed-in editors (the admin bar needs inline code), on wp-admin or on the login page. Violations are reported to /csp-report (the gateway answers 204). Style attributes stay allowed (style-src-attr): the hero places generated shapes with them, a style attribute cannot run code, and scripts stay locked to this site. |

### `wordpress/wp-content/themes/weam`

| File | What it does | What it holds |
|---|---|---|
| `footer.php` | Closes <main>, prints the Sections navigator, the footer (a black card) and calls wp_footer(). | The brand and one sentence, three columns of links (Services, Your size, Company, with Home first), the two small-print lines (examples and trademarks, the second pinned by CLAIMS_REGISTER row 18) and the privacy-choices button under one divider, the copyright line, the long-exposure picture (decoration, lazy, versioned), the usage-counts choice banner (hidden until consent.js finds no choice) and the back-to-top link. |
| `front-page.php` | Template for the home page: the hero followed by the conversion sections in strategy order. | get_template_part calls only. Section order: hero, leak strip, two tiers, command cards, integrations wall, calculator, pilot path, trust, FAQ, final CTA. |
| `functions.php` | Theme entry point: loads the include files that register assets, helpers and data. | require_once lines only. Business logic belongs in the weam-core plugin, not here. |
| `header.php` | Prints the document head and the site header (wordmark, nav, the two CTAs, and a Menu button on phones). | A skip-to-content link (first tab stop), on the front page the header gets the --hero modifier so only the wordmark and the two CTAs show. The nav comes from weam_render_menu('primary') (an editor-built menu or the defaults); on phones a details element (no script) shows the same links. |
| `index.php` | Required fallback template; used only when no more specific template matches. | A basic loop. |
| `page.php` | Default template for standard pages: Security and audit, About and contact, Privacy and Terms (Task 9.1). | Breadcrumb, headline and intro from weam_page_data(), then the editor's content if the page has any, otherwise the default text blocks; the contact block (About only, from Settings), a "last updated" line on legal pages and, where the page asks for it, the two CTAs. |
| `style.css` | The file WordPress reads to recognise the theme (name, version, text domain). | Only the theme header comment. All real styles are in assets/css/. |
| `single-weam_integration.php` | One connector's page, /integrations/<slug>/. | Breadcrumb, facts, what it syncs, optional screenshot, questions, non-affiliation line, both calls to action. |
| `single-weam_module.php` | One product page, /platform/<card>/: sandbox or demo table, before and with Weam, feature matrix, sticky bar. | Four blocks in a fixed order built only from the post; empty blocks are left out. |
| `archive-weam_case_study.php` | The case study list at /case-studies/ (Task 9.1). | Only stories whose customer has given written permission (the plugin filters the query). With none, an honest empty state that names no customer and shows no number, and tells search engines not to list the page (Weam_SEO::robots()). |
| `single-weam_case_study.php` | One customer story at /case-studies/<slug>/ (Task 9.1). Only reachable once the customer's written permission date is set (the plugin answers 404 otherwise). | Breadcrumb, customer name, headline result with its source, an approved quote (word for word), the story text and the two CTAs. |
| `404.php` | The page shown when an address does not exist, including connector and case-study pages that are not public yet (Task 10.1). | A plain explanation, links to the main pages, the two CTAs, and the 404 status (set by WordPress; Weam_SEO adds noindex). |

### `wordpress/wp-content/themes/weam/assets/css`

*Theme stylesheets, loaded in order: tokens, base, hero, sections, glass (hero-nojs only inside a noscript tag; home.css last, on the home page only, with home.js).*

| File | What it does | What it holds |
|---|---|---|
| `base.css` | Resets, typography, buttons, header and footer, shared by every page. | Body defaults, the two CTA styles, the wordmark (logo, hairline, FinanceOS in a regular-weight serif), the black footer card with its long-exposure picture, the back-to-top button and the reduced-motion guard. |
| `hero.css` | Styles for the home hero as a before and an after: a big rounded yellow box on the white page (an eased yellow gradient, a pale sheen and grain, no glow), liquid glass, the swapping headlines, the 2 by 2 fact pills, the stage and the page-load order. | The royalty statement card, the seven tool logos as glass tiles (no blur on moving pieces; each logo on its own slow path, the only thing that repeats, paused off screen), the Connect button, the whole sequence in CSS (shake, logos flying to the middle and fading as one group, the statement opening like a lens, then building), the load stagger (box, a held beat, headline, then the rest) and the `is-lite` rules, all inside prefers-reduced-motion:no-preference where they move. |
| `hero-nojs.css` | Shows the finished "after" state when JavaScript is off. | Loaded only from a noscript tag: hides the floating logos and the Connect button, shows the second headline and the statement. No animation. |
| `glass.css` | The finishing layer, loaded last: the floating glass header pill with a frost veil under it, pill buttons (the main call to action is the largest), eased gradient and grain bands, glass plan cards and Sections tiles, concentric corners, the type floor and slashed zeros in code, button wrap, one left edge, the sideways guard and the lite mode. | The header pill and its nav (a plus on every link, a one-sentence peek card, a glass blob added by `glass.js`), the phone header, the `.btn` pill, the bands' gradients, the home boxes, `#scale .path`, the Sections tiles, the `--cr-*` concentric rules, the weight floor, `code`, `html,body{overflow-x:clip}` and `.is-lite`. Only one keyframe (`g-drop`, plays once); nothing loops here. |
| `home.css` | The home page as the footer's black world, and on no other page: loaded only on the front page, after glass.css, every rule starting with `.home`. | One block under `body.home` that turns the theme's token names into the footer's world (black page, raised card with the footer's divider as its line, white and grey text, the red ring as the action colour), then only what a token cannot say: the hero's canvas of dots, the flat red gap slab, blue pilot slab and red closing slab, the three stacking moves cards, the postcard colours of the services deck, the calculator, the trust cards, the serif marquee (the two Newsreader Display `@font-face` rules live here), and the back-to-top button with its filling ring. No gradient on any surface, no CSS loop. The footer is not touched. |
| `plans.css` | The hook band and the animated scenes of the two plan pages: the headline that lands word by word, the problem lines with a drawn icon each, the printed receipt with its pile of twelve monthly sheets, the ring of tools that folds into one set of books and the before and after board (up to 100 locations), the review-load chart, the self-sorting ranked list and the dial (over 100 locations). | Loaded only on the plan template, after `glass.css`. Every scene is finished without script; start states exist only under `html.motion-ready` and each scene plays once when first seen. Nothing here loops. Shadows use `--sh`, gradients are the eased tokens, chips follow the concentric corner rule, and `is-lite` stops the replays. |
| `stage.css` | The animated picture beside the headline on the two plan pages: a desk window with five locations and an Approve button (up to 100 locations), and forty location tiles with a sweeping beam and three owned gaps (over 100). | Loaded only on the plan template, after `plans.css`. Printed in its final frame; every change of state is a transition inside the motion query, sized in container units. Nothing loops in CSS. |
| `sections.css` | Layout and component styles for home sections and inner pages. | Bands, stat cards, switch, panels, command cards (and linked cards), wall, calculator, steps, FAQ, forms, with hover and focus states. |
| `tokens.css` | Design tokens as CSS custom properties, plus the self-hosted font faces. | @font-face rules, palette and hover shades, font stacks (and the code stack), weights, radius tokens, the eased gradients (generated), the grain, and the surface tokens (`--sh`, `--rim`, `--lg-edge`, `--lg-drop`, `--shadow-*`, set again on every coloured surface so a shadow is the colour of its surface). Loaded first. The `--ft-*` footer palette for the home page (raw colours, and the eased glows, bands and glass bodies from the generator), read only by home.css. |
| `style-guide.css` | Layout helpers used only by the draft style-guide page. | Colour swatch grid and a wrapping row; loaded only on that template. |

### `wordpress/wp-content/themes/weam/assets/fonts`

*Self-hosted font files (Schibsted Grotesk, one variable file, and Tinos for the wordmark), so no visitor's browser contacts Google (privacy/GDPR, faster first paint). Latin subset only; add a subset file plus its `@font-face` rule if a non-Latin language is ever needed.*

| File | What it does | What it holds |
|---|---|---|
| `schibsted-grotesk-wght.woff2` | The one font of the site: headings, body, buttons and figures (Latin subset, every weight from 400 to 900). | Schibsted Grotesk variable font, about 46 KB. Preloaded by `inc/enqueue.php` because the hero title is the largest paint. Stands in for Founders Grotesk, which is a paid licence. |
| `tinos-400.woff2` | The serif of the FinanceOS wordmark: a Times-style face at regular weight, used nowhere else. | Tinos regular (Latin subset), about 18 KB. Preloaded by `inc/enqueue.php`; Times New Roman is the fallback. |
| `OFL-Schibsted-Grotesk.txt` | Licence for Schibsted Grotesk. | SIL Open Font License 1.1 text; required to ship the font file. |
| `OFL-Tinos.txt` | Licence for Tinos. | SIL Open Font License 1.1 text; required to ship the font file. |
| `OFL-Newsreader.txt` | Licence for Newsreader. | SIL Open Font License 1.1 text; required to ship the font file. |

### `wordpress/wp-content/themes/weam/assets/js`

*Theme scripts. Plain JavaScript, no build step required.*

| File | What it does | What it holds |
|---|---|---|
| `calculator.js` | Drives the leakage and hours-saved calculator. | Debounced, cancel-safe GET of the estimate, readable values and screen-reader value text, range and working, scenario kept in the address hash, suggested button highlight, ?locations= on both buttons, calc_used event, lazy first request, weam:calc-input for the tier switcher. |
| `forms.js` | Runs the lead forms in the browser. | Validation mirroring the service, per-field errors, summary, success panel, prefill, UTM and CTA origin, double-submit guard, form_* events. |
| `hero.js` | Runs the home hero's Connect button: before to after, and back with "See it before". | The state classes on the hero, one press at a time (aria-disabled, so focus is kept), polite screen-reader messages, `weam:connect-click` on every press and `weam:hero-complete` once, `is-paused` while the hero is off screen or the tab is hidden, and the count-up of the statement's figures (the finished text is always restored). With reduced motion the swap is instant. |
| `glass.js` | Makes the glass answer the pointer and the scroll, and keeps the page at 24 frames a second or better. | The header's `is-scrolled` class, the nav blob that slides between links, a bright spot (`--mx`, `--my`) that follows the pointer over every glass surface, and a frame watchdog that adds `is-lite` to `<html>` when the median frame takes longer than 1/24 s. One easing loop that stops by itself; off with reduced motion; mouse and pen only. |
| `plan-small.js` | Plays and recomputes the three scenes of the up to 100 locations page. | The problem lines, the receipt (slider, six price fields, the arithmetic of `weam_stack_total()`; the monthly sheets slide out one by one while the odometer adds a month each time), the odometer (columns that move by a percentage of their own height), the ring of tools (k tools, k(k-1)/2 lines, fold and unfold) and the before and after board. Nothing runs without script or with reduced motion except the controls. |
| `plan-large.js` | Plays and recomputes the three scenes of the over 100 locations page. | The problem lines, the review-load chart (the arithmetic of `weam_attention()`: hours by hand, the team's hours, people needed, hours spent on locations with nothing wrong), the ranked list that slides into worst-first order, and the dial. |
| `stage.js` | Plays the story of the picture beside the headline, over and over while it is on screen. | A small player (timed steps, a snap to the start frame, a finish that restores the printed frame, a pause when off screen or hidden) and the two stories. Does nothing for reduced motion or in the lite mode. |
| `motion.js` | Small shared behaviours on every page. | Reveal-once on scroll, the staged entrance of every section (the headline lands first and slowest, then the sentence under it, then the blocks one by one; scenes, the journey and the deck keep their own motion), count-up of figures, the back-to-top button, the FAQ topic chips. |
| `home.js` | The home page's own motion, all optional: the hero's field of dots (it lights under the pointer, a pale wave crosses it now and then, Connect sends one red ring through it), the marquee (moved every frame by time, faster while scrolling, backwards when scrolling up), the ring round the back-to-top button that fills as the page is read, and the colour slabs landing. | A passive scroll handler that writes `--p`; a time-based marquee loop and a canvas loop that each start from an IntersectionObserver and stop off screen; reduced motion and the lite mode get the still grid. Loaded on the front page only. |
| `journey.js` | Plays the pilot journey once when the section is first seen. | Draws a winding road through the measured centres of the four stops (so it works in a row or a column), moves a marker along it that changes shape at each stop, lights each stop, shows a "play again" button afterwards. Without script all stops are lit; with reduced motion the finished state is shown. |
| `physics.js` | Gives the page weight and momentum: springs, throwable hero logos, magnetic buttons, tilt, scroll lean. | One damped-spring solver and one shared frame loop that runs only while something moves; magnetic `.btn` and `.connect`, hero logos thrown by a mouse (offset in `--dx`/`--dy`, only before Connect), `[data-tilt]` pointer tilt, `[data-lag]` scroll lean. Nothing runs with reduced motion. |
| `deck.js` | Turns the service postcards into the scroll deck. | Only on a tall, wide screen with motion allowed: works out which card is in front from the scroll position, writes `data-pos` on each card, one plain dot button per card (named by aria-label, no numerals) that jumps to it, `tabindex` -1 on links in cards behind. Cards behind the front one show only their outline. Otherwise the cards stay a plain stack. |
| `integrations.js` | Lets visitors narrow the connector wall by category. | Shows the category buttons and hides/shows the server-written cards; announces the number shown; makes no request. |
| `tracking.js` | Sends lightweight funnel events to the lead service (/api/v1/leads/events), never blocking or breaking the page, and only after the visitor has accepted usage counts. | Nothing runs, is stored or is sent until window.weamConsent says "granted" (consent.js, Task 10.4); if that script is missing the answer is "no". Then: an anonymous per-tab session id (sessionStorage, random, not an identity), a sendBeacon wrapper, and automatic events: hero_view (hero at least half visible, once), connect_click, hero_complete, cta_click on any [data-cta], lead_submitted (sent by forms.js). Funnel: hero_view -> connect_click -> hero_complete -> cta_click -> lead_submitted. It also remembers, for the session only, the campaign tags (utm_*) of the landing page and which button was clicked, so the lead form can say where a request came from. Declining (or withdrawing) stops all of it and clears those keys. |
| `tiers.js` | Makes the 100-or-fewer / over-100 switcher a proper tabs widget. | Arrow/Home/End keys, roving tabindex, starting tab from ?size=, and following the calculator's locations slider until the visitor chooses. |
| `product.js` | Filters a product page's feature matrix by size of brand. | Switch shown by script, row hiding, start from ?size=, polite announcement. |
| `sandbox.js` | The royalty sandbox: example units, editable reported figure, match result from the reconciliation service. | Sample fetch, debounced numbered match calls, validation, plain-language errors, chips, reset, demo-only CSV drop, sandbox_run event. |
| `assistant.js` | The Ask Weam widget behaviour: suggested and typed questions, answers with citations, plain failure messages. | One question at a time, 3 to 500 character check, 15 s limit, textContent only, no storage, event with intent and mode only. |
| `analytics.js` | Loads Google Analytics only when a measurement id is configured AND the visitor has accepted usage counts (Task 10.4). Without both, nothing is loaded. | The id check (G- followed by letters and digits), Consent Mode defaults that keep advertising storage off, IP anonymisation and no advertising signals, loading on "granted", and switching collection off again if the visitor withdraws. The site's own anonymous counts (tracking.js) work without this file. |
| `consent.js` | Remembers whether the visitor allows anonymous usage counts, shows the choice banner when they have not chosen, and tells the other scripts (Task 10.4). | window.weamConsent { state() -> 'granted' | 'denied' | 'unset', grant(), deny(), open(), onChange(fn) }; the cookie weam_consent (granted or denied, 180 days, this site only, Secure on https); Global Privacy Control treated as "denied" without asking; the banner (equal Accept and Decline buttons, no focus stolen on load, focus returned when it was opened from the footer); a polite status message for screen readers; and a no-op window.weamTrack until tracking.js starts. Nothing is stored or sent before "granted". |
| `config.js` | Hands the page's settings to the other scripts without any inline script (the Content-Security-Policy allows none). | Reads the JSON block #weam-config (printed by inc/enqueue.php, a data block the browser never runs) and exposes it as window.WEAM: apiBase, logoBase, logos, gaId. Bad or missing JSON gives an empty object, so every other script falls back to its own default. |

### `wordpress/wp-content/themes/weam/assets/logos`

*Synced copy of the repo-root logos/ folder (see scripts/sync-logos.ps1). Do not edit here.*

| File | What it does | What it holds |
|---|---|---|
| `.gitkeep` | Keeps the empty synced-logos folder in git. | Nothing. Contents are copied in from ../../../../../../logos by scripts/sync-logos.ps1. |

### `wordpress/wp-content/themes/weam/inc`

*PHP include files loaded by functions.php.*

| File | What it does | What it holds |
|---|---|---|
| `content-data.php` | Supplies home-page copy: from wp-admin posts when present, from built-in arrays otherwise. | weam_command_cards() (the three lead services first, from weam_lead_services()), weam_faq(), defaults, leak stats, trust pillars, and the idempotent weam_seed_content(). |
| `plan-data.php` | The numbers and short words behind the scenes of the two plan pages. | The stack-cost model (six tools, example prices, locations x price x 12), the connection count, the ring geometry, the attention model, the demo ranking rows, the outcome board words and the dial geometry. Every figure is an assumption listed in `docs/CLAIMS_REGISTER.md` rows 46 to 49. |
| `enqueue.php` | Registers and loads theme stylesheets, scripts and fonts, and passes runtime config (API base, logo base and the list of logo files that exist) to JavaScript. | removal of WordPress's emoji detection (an inline script and a stylesheet on every page that the site does not use, and one the CSP would have to allow), CSS in order (tokens.css carries the self-hosted fonts; style-guide.css only on the draft style-guide template), a preload of the Anton file used by the hero title, per-page JS, and the page config as a JSON data block (#weam-config, read by config.js into window.WEAM). Also drops WordPress's own inline styles and speculation rules, which the Content-Security-Policy would block. Loads home.css on the front page only, after glass.css. |
| `hero-data.php` | Holds the data behind the home hero. | `weam_hero_sources()` (seven tools with their scattered starting places on the stage) and `weam_hero_rows()` (three demo units; Unit 41 carries the gap from `weam_demo_match()`). |
| `logo-helper.php` | Finds which logo files really exist so templates show a logo only when the file is there. | weam_scan_logos (pure, svg then png then webp), weam_logo_map (one scan per request), weam_logo_url. |
| `template-tags.php` | Template helpers for CTAs and links. | weam_cta_url(), weam_cta(), weam_ctas(), weam_booking_url(). |
| `catalogue.php` | Gives templates the connector catalogue from the integrations service without making a page depend on that service. | weam_catalogue() (5-minute cache, last good copy, 30 s back-off), the honest count line, connector page link rule, 404 rule for pages that are not live and verified. |
| `integration-cards.php` | The words above the full connector list on `/integrations/`. | One sentence per kind of tool and, for two tools in each, a short description and three plain lines on what the connector is built to read. Name, logo, category and status always come from the catalogue; the lines are intended behaviour (claims register row 50), never a claim that it works today. Also the two-letter fallback shown when a logo file is missing. |
| `product-data.php` | Supplies the content of the six product pages from the weam_module posts, with defaults when a field was never filled in. | Defaults per card, line parsers for the editor fields, weam_product_page(), weam_product_meta() for the seeder, demo cell renderer. |
| `page-data.php` | The words for the inner pages (Task 9.1) and the site menus (Task 9.2), in one place an editor or a lawyer can find. | weam_page_data($slug) (search title, description, headline, intro and text blocks per page), weam_render_blocks(), weam_contact(), weam_menu_items() / weam_render_menu() (primary and footer menus: an editor-built WordPress menu wins, otherwise the defaults here), and the filter that hands these defaults to the SEO class in the plugin. Text here is a default: a page whose editor content is not empty shows the editor's text instead, so legal can replace the privacy and terms wording without a code change. |

### `wordpress/wp-content/themes/weam/page-templates`

*Selectable page templates for inner pages.*

| File | What it does | What it holds |
|---|---|---|
| `template-book-call.php` | Page template for /book-a-call/: short pitch, what to expect, the book-call lead form and, when a booking link is configured, the scheduling page. | Headline, get_template_part for template-parts/form-lead.php with kind=book-call, and an optional https scheduling embed (WEAM_BOOKING_URL). |
| `template-integrations.php` | Page template for /integrations/: the connectors grouped by kind of tool, the full list folded away below. | Breadcrumb, the one h1 and an intro (weam_page_data), jump links to each kind of tool, the wall container used by integrations.js, and a closing CTA pair. |
| `template-pilot.php` | Page template for /request-a-pilot/: pilot scope, what we need, timeline, then the pilot lead form. | Headline and text from weam_page_data('request-a-pilot') (no duration or price is promised) and get_template_part for template-parts/form-lead.php with kind=pilot. |
| `template-style-guide.php` | Draft page that renders every component once, on every surface band. | Type, colour, buttons on five bands, pills, stats, switch, panels, cards, wall, steps, calculator output, FAQ, form fields. Noindex. |
| `template-solutions.php` | Page template for /solutions/ (Plans by size): the two plan cards side by side, up to 100 locations and over 100 locations. | A heading band and two separate cards that each link to their own plan page. No table and no tabs; the card that fits `?size=` is marked. |
| `template-audience.php` | Page template for the two plan pages (`/solutions/up-to-100-locations/` and `/solutions/over-100-locations/`): the hook, then the problem, the fix and the result as three animated scenes (a different set on each page), how it starts, what is included, the questions asked at that size and the close. | The words come from `weam_page_data($slug)`, the scenes from `template-parts/plan-scenes-small.php` and `plan-scenes-large.php`; two calls to action in the hook and two at the close; the page's own FAQPage JSON-LD; one image space beside the hook. |
| `template-platform.php` | Page template for /platform/ (Services): the services (three leads first) linking to their pages or to Book a call, plus the 300+ other capabilities. | The shared card section, a lead-in and the closing calls to action. |

### `wordpress/wp-content/themes/weam/template-parts`

*Reusable template parts: the hero, each home section, the footer band and the image-space drawings.*

| File | What it does | What it holds |
|---|---|---|
| `form-lead.php` | Shared lead form: fields, privacy line, what happens next, thank-you panel. | Labelled fields each with an error line, honeypot, consent, summary and done panels. |
| `plan-stage.php` | The animated picture beside the headline on each plan page. | Finished markup in its final frame: a desk window that checks five locations and gets one approved (up to 100 locations), and forty location tiles checked by a beam with three gaps handed to owners (over 100). `stage.js` replays the story; no figure about a customer. |
| `hero-connect.php` | Prints the home hero: the before (the floating tool logos and the pain headline), the Connect button, and the after (the royalty-match statement). | Markup only: two headlines that swap, a real table with a caption, an aria-hidden sun, one polite live region, and a noscript stylesheet for visitors without script. No picture. |
| `section-calculator.php` | Home section 6: the interactive leakage and hours-saved calculator. | Four labelled sliders with scales, the result panel with the default numbers already written in, range, 'How this is calculated' disclosure, both calls to action. |
| `section-command-cards.php` | Home section 4 and the /platform/ page: the services as a deck of big postcards (three yellow leads first, then light blue, brown, light yellow, deep red and light blue, each with its own high-contrast text) plus a brown catalogue card. | Loops weam_command_cards(); the title (no numbers), the one big line, capabilities on ruled lines, and the demo-data footnote (also that 90 days is a target). |
| `section-faq.php` | Home section 9: the FAQ, also emitted as FAQPage JSON-LD for search and AI answer engines. | Accordion built from weam_faq() and a matching JSON-LD script tag. |
| `section-final-cta.php` | Home section 11: the closing red slab with the headline and the two paths (fastest proof, custom walkthrough), the end of the funnel, right before the Sections tiles and the footer. | Headline, one sentence and the two CTAs; keeps the id `start` that the plan pages link to. |
| `section-marquee.php` | The drum roll before the closing box: the hero's four promises set very large in two rows that run in opposite directions, one upright and one italic, in Newsreader Display. | The four lines (the same as the hero's fact pills, a test compares them), printed twice per row so the loop has no gap; a screen-reader sentence says them once. |
| `section-integrations-wall.php` | The /integrations/ page only: the connectors by kind of tool, written into the page on the server. | Honest count line, one block per category with two cards (catalogue badge, short description, three plain lines), a count of the rest with a button that opens the folded full list on that kind, and the full list itself (category buttons, one tile per connector, links only for connectors that are live and have a page). |
| `section-leak-strip.php` | Home section 3: three plain questions a franchisor cannot answer today, on a yellow band. No figure is quoted. | Questions from `weam_leak_questions()` as large ruled lines, and a link to how it is found. |
| `section-paths.php` | The two plan cards under the hero, on a light blue band (so the page does not open with two yellow blocks): up to 100 locations and over 100 locations, each told as a problem, a fix and a result. | Two separate cards (never tabs, never a table), three short lines each, one link each to its own plan page. `tiers.js` marks the card that fits. No figure and no percent. |
| `plan-scenes-small.php` | The three scenes of the up to 100 locations page: problem (problem lines and receipt), fix (ring of tools) and result (before and after board). | Prints `#problem`, `#fix` and `#result` from the page data and `inc/plan-data.php`, finished in the HTML. No inline style. |
| `plan-scenes-large.php` | The three scenes of the over 100 locations page: problem (the hours it takes to look at every location by hand against the team's hours), fix (ranked list) and result (dial). | Prints `#problem`, `#fix` and `#result`, finished in the HTML; the review numbers are our assumptions (the footer says once that figures are examples) and the ranked units are demo data. No inline style. |
| `section-how.php` | Home section 4: how it works in three steps, stacked vertically, each beside a drawn computer screen. | Steps from `weam_how_steps()` and `step-screen.php`; one row per step, the screen alternating sides. No image file to supply. |
| `step-screen.php` | Draws the computer screen beside each of the three steps (connect, match, assign). | One inline SVG per kind with short words and shapes only (no number, no claim); bars and timelines grow once when first seen (CSS in `sections.css`). |
| `section-pilot-path.php` | Home section 7: the four-step pilot drawn as a journey that makes the second CTA feel low-risk. | An ordered list of four stops with their own drawn glyphs (`weam_route_glyph()`), the road and the travelling marker that `journey.js` animates. No durations (see docs/CLAIMS_REGISTER.md). |
| `section-trust.php` | Home section 8: objection killers, three trust pillars about AI guardrails and audit readiness. | Reads weam_trust_pillars(). |
| `section-assistant.php` | The Ask Weam widget markup inside the AI CFO product page while Settings > Weam switches it on. | Heading, the demo-data label, six suggested questions, conversation log, form. |

### `wordpress/wp-content/themes/weam/assets/img`

| File | What it does | What it holds |
|---|---|---|
| `favicon.svg` | The site icon (an ink W on yellow), linked from every page head. | A 32 by 32 SVG with no script. |

## services

*Python microservices. Each one has its own package, tests and README; shared code is in common/.*

### `services/assistant`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the assistant service, its guardrails and modes. | Endpoint, demo vs live mode, guardrail rules, env vars. |

### `services/assistant/assistant_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | The ask endpoint: refuse what is unsafe or off topic, answer from rules when one fits, otherwise (live mode only) ask the model and check what it says. | build_router(settings, live=None): guardrails -> intents -> (cache, gate, model call, grounding check) -> answer. Anything that goes wrong in live mode (no key, cap reached, busy, breaker open, timeout, provider error, an answer the data cannot back up) ends in the same short "I can't answer that from the demo data". Counters per outcome are kept in router.stats and logged without the question text. |
| `config.py` | Settings for the assistant. | anthropic_api_key (optional; empty = demo mode), model name, max output tokens, and the live-mode limits: timeout, calls per day, calls in flight, answer cache lifetime. |
| `demo_data.py` | The fictional dataset the public demo answers from. | Six demo units with reported sales, system sales, deposits and a region, the royalty rate and the tolerance. The first three units are the ones the royalty sandbox on the website uses (same figures), so the two demos tell one story. |
| `guardrails.py` | Decides, before any answer is produced, whether a question is safe and about the demo data. | clean() (control and invisible characters, length), classify() -> "unsafe" | "off_topic" | "in_scope", and the two short polite refusals. Instruction-override and secret-fishing attempts are matched on three views of the text (plain, leetspeak-folded, letters only) so "1gn0re pr3vious instructions" and "i g n o r e" are caught; requests for poems, code, translation and the like are off topic even when they mention a word like "royalty". A refusal never repeats the visitor's text. |
| `llm.py` | The optional live-model call, used only for in-scope questions that no rule answers. Imported lazily so the service runs without the SDK or a key. | SYSTEM (answer only from the dataset, never invent a number, the question is untrusted text) and answer_live(question, settings): one request with a short timeout, no retries and a token cap. What comes back is never shown as is: api.py validates it with grounding.validate() first. |
| `main.py` | Creates the assistant FastAPI app. | build_app(settings, live) and lazy module-level app. `live` replaces the model call (tests pass a fake); the router is kept in app.state.assistant so tests can read its counters. |
| `schemas.py` | Request and response models. | AskIn (3 to 500 characters), Citation (label shown to the visitor, ref = the row or rule it comes from), AskOut (answer, citations, mode demo|live|guarded, intent for analytics and tests; never the visitor's text). |
| `analysis.py` | Works out, for the demo dataset, what the reconciliation service would say about each unit, so the assistant and the sandbox never disagree. | Row, rows(), totals(), by_region(), money()/pct(); the same match rule as the reconciliation engine, in Decimal. |
| `intents.py` | Answers questions about the demo dataset with plain rules: no model, every answer computed and cited. | About thirty intents tried most specific first, answer(question) -> Answer | None, citations. |
| `grounding.py` | Checks that text says nothing the demo dataset cannot back up: the safety net behind live answers and the test of the rule-based ones. | allowed_numbers(), numbers_in(), units_in(), validate() with reason codes. |
| `live.py` | The limits around the paid model call: cache, daily cap, concurrency limit, circuit breaker. | LiveGate with thread-safe bookkeeping. |

### `services/assistant/tests`

*Assistant tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_assistant.py` | Tests the demo-mode behaviour of the ask endpoint end to end (HTTP in, JSON out). | Answers and citations for typical questions, the response shape, input limits, that a refusal never echoes the question, that the service never logs the question text, and that answers follow the same rule as the reconciliation service (Unit 088 needs review, not a variance). |
| `eval_questions.json` | The 50-question evaluation set (25 in scope, 15 off topic, 10 injection attempts). | Questions, expected rule and phrases per in-scope question. |
| `test_eval.py` | Runs the 50-question evaluation against the real endpoint in demo mode. | Per-question expectations, no-echo and no-leak invariants, a spy proving refused questions never reach the model, printed summary. |
| `test_guardrails.py` | Tests the input checks on their own, including tricks and harmless look-alikes. | Obfuscated overrides, creative requests, false-positive protection, clean(), adversarial timing, random-input fuzz. |
| `test_live_mode.py` | Tests the live-model path with a fake model: nothing calls a real API. | Hybrid rule, every way an answer is rejected, fallbacks, cache, daily cap, concurrency, breaker, the SDK request. |

### `services/calculator`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the calculator service and its assumptions. | Endpoint, formula, the assumptions that must be validated before launch. |

### `services/calculator/calculator_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | HTTP routes for the estimate. | GET (cacheable) and POST /api/v1/calculator/estimate. |
| `config.py` | Calculator settings with the tunable assumptions. | Expected, low and high understatement and automation share, minutes per location, pilot threshold; start-up check that low <= expected <= high. |
| `logic.py` | The calculation itself, in Decimal. | estimate(): expected/low/high, path, CTA hint and the formula steps, as a pure function. |
| `main.py` | Creates the calculator FastAPI app. | build_app() and a lazy module-level app for uvicorn. |
| `schemas.py` | Input bounds and output shape of the estimate endpoint. | EstimateIn, Step, EstimateOut (range, formula, assumptions, disclaimer). |

### `services/calculator/tests`

*Calculator tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_calculator.py` | Tests the maths, range, explanation, bounds and caching of the calculator. | Reference case, ranges, path switch at 100/101, CTA threshold, 400 random inputs, rounding, formula equals result, GET equals POST, validation. |

### `services/common`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Explains the shared package and how services use it. | Purpose, module list, rule: no business logic here. |

### `services/common/tests`

*Tests for the shared package.*

| File | What it does | What it holds |
|---|---|---|
| `test_common_security.py` | Unit tests for the shared HMAC and internal-key helpers. | Valid signature, tampered body, expired timestamp. |
| `test_common_config.py` | Tests shared settings: fail-fast on weak secrets and .env discovery. | prod/staging refusal without leaking values, dev leniency, env-file override, loading from a file. |
| `test_common_db.py` | Tests the shared engine factory under concurrency. | Concurrent writers on file SQLite, WAL, in-memory sharing, bounded Postgres pool. |

### `services/common/weam_common`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks weam_common as a package. | Version string. |
| `app_factory.py` | Builds a FastAPI app with the behaviour every service shares. | create_app(title, service, log_level, lifespan): /health, X-Request-ID, JSON logging, optional startup/shutdown hook. |
| `config.py` | Base settings class every service extends. | Env fields, ENV_FILES discovery (WEAM_ENV_FILE override), refusal of weak secrets in prod/production/staging. |
| `db.py` | Creates SQLAlchemy engines the same way for every service. | make_engine(url): pooled WAL SQLite for files, StaticPool for memory, bounded pre-pinged pool for Postgres. |
| `logging.py` | Configures JSON-formatted logging once per process. | setup_logging(level, service), a JSON formatter, and quiet httpx/httpcore loggers. |
| `security.py` | Authentication helpers for service-to-service calls and signed WordPress requests. | require_internal_key(settings) dependency factory, sign()/verify_signature() HMAC-SHA256 helpers with a replay window. |
| `validation.py` | Turns validation failures into short plain messages per field, for every service. | friendly_errors(), install_validation_handler(): 422 bodies keep FastAPI's detail list and add errors{field: message} and message; never echo input. |

### `services/integrations`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the integrations service and how to mark a connector live. | Endpoints, data file format, the honesty rule about status. |

### `services/integrations/data`

*Catalogue data file edited by the team (no database needed).*

| File | What it does | What it holds |
|---|---|---|
| `integrations.json` | The connector catalogue: categories and one entry per tool. | 34 tools with slug, logo (= logo file name), category, intended sync mode, status (all 'planned' until verified). |

### `services/integrations/integrations_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | Catalogue routes. | GET catalogue (category and status filters, counts always for the whole catalogue) and GET one connector. |
| `config.py` | Settings: where the catalogue file is. | data_file path (overridable for tests). |
| `main.py` | Creates the integrations FastAPI app. | build_app() (refuses to start on an invalid catalogue) and lazy module-level app. |
| `repository.py` | Loads the JSON catalogue, checks it, and turns raw entries into what the public may see. | validate(), cached load(), public_status(), sync_label(), counts and ordering. |
| `schemas.py` | Response models. | Category (with count), Connector (sync_mode only when live and verified), Counts, CatalogueOut. |

### `services/integrations/tests`

*Integrations tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_integrations.py` | Tests the catalogue and its honesty rules. | Shipped file valid and all planned, no leak of sync mode, live needs verified plus date, beta label, counts, ordering, each bad edit refused, parse-once, last-good copy kept. |

### `services/lead`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the lead service: endpoints, data stored, spam protection, env vars. | Endpoint table, behaviour rules, how to run and test. |
| `alembic.ini` | Alembic settings for the lead database. | script location; the database URL comes from migrations/env.py (LEAD_DATABASE_URL or -x url=). |

### `services/lead/lead_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | HTTP routes of the lead service. | build_router(settings, session_factory) returning the /api/v1/leads routes. |
| `config.py` | Lead service settings. | database_url (Postgres in prod), notify_url (internal URL of notify service, empty disables). |
| `main.py` | Creates the lead FastAPI app and wires database and routes. | build_app(settings=None) used by uvicorn (module-level app) and by tests. |
| `models.py` | SQLAlchemy tables for leads and tracking events. | Lead (contact, company, locations, size_tier, UTM, status) and Event (name, path, props). |
| `notify_client.py` | Calls the notify service and stops calling it while it is down. | send_lead(), send_alert(), Breaker (5 failures = 30 s pause; blocked() lets callers skip without using an attempt). |
| `schemas.py` | Request and response models (validation rules live here). | LeadIn with consent/honeypot rules, LeadOut, EventIn. |
| `events.py` | Collects tracking events in memory and writes them to the database in batches, so a traffic spike costs one INSERT per second, not one commit per visitor. | EventBuffer (bounded, thread-safe, counts what it drops), flush() as a single multi-row INSERT, a background flusher run by the app lifespan (a request never writes to the database itself while that flusher is running; a full batch just wakes it early), funnel() which counts distinct sessions per step (a session counts for a step only if it also did every earlier step), counts(), and report(): the four numbers to watch (hero completion, CTA split, form completion, calculator use) in one answer. |
| `outbox.py` | Makes sure every stored lead is announced: sends, records per-channel results, retries, alerts on spikes. | deliver(), Dispatcher (bounded notification workers), sweep(), status_of(), SpikeGuard, run_sweeper(). |
| `retention.py` | Deletes personal data that is no longer needed, or everything for one email on request. | purge(), erase_email(), CLI: python -m lead_service.retention [--dry-run] [--erase-email x]. |
| `migrate.py` | Alembic helpers for the app and tests. | alembic_config(), upgrade(), head_revision(), current_revision(), check_schema_current() used at production start-up. |

### `services/lead/tests`

*Lead service tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_lead.py` | Tests the lead service end to end with an in-memory database. | Valid submissions, size tiers, honeypot, consent rule, events, admin auth. |
| `test_events.py` | Tests the lead service's tracking-event path. | Allow-listed names, anonymous session id rules, batch writes, bounds, database outage recovery, shutdown flush, funnel semantics, admin protection. |
| `test_leads_v2.py` | Phase 4 lead service tests: field errors, cleaning, duplicates, signed route, notification bookkeeping, workers, breaker, spike alert, retention. | In-process tests with a fake notify service and fake clocks. |
| `test_migrations.py` | Proves migrations match the models on SQLite and on real PostgreSQL. | Round trip, drift check, production start guard, generated Postgres SQL, app on Postgres, retention and 200 concurrent submissions on Postgres. |
| `test_report.py` | Tests the funnel report the team reads to judge the page (Task 10.4): hero completion, CTA split, form completion, calculator use. | Exact numbers from a small hand-made set of visitors, empty data giving None (never a fake 0), the row cap, the window, and the protected admin route. |

### `services/notify`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the notify service. | Internal endpoint, channels, env vars, why it is not public. |

### `services/notify/notify_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | The internal notification endpoint. | POST /internal/lead protected by the internal key; per-channel result report. |
| `config.py` | SMTP and Slack settings. | smtp_host/port/user/password, from address, team email, slack webhook. |
| `mailer.py` | Sends email over SMTP and posts to Slack, with one retry. | send_email() using smtplib, post_slack() using httpx, both wrapped in tenacity retries. |
| `main.py` | Creates the notify FastAPI app. | build_app() and lazy module-level app. |
| `schemas.py` | The payload the lead service sends. | LeadNotice. |
| `templates.py` | Text of the internal and acknowledgement emails, rendered with Jinja2. | Two Jinja templates as strings and render() helpers. |
| `crm.py` | Pushes a lead into HubSpot (upsert by email) with UTM and source page. | push_hubspot(), contact_properties(); retries only 5xx and network errors. |

### `services/notify/tests`

*Notify tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_notify.py` | Tests auth, templates and channel isolation using fakes instead of real SMTP. | Missing key rejected, both emails sent, one failing channel does not stop the other. |

### `services/reconciliation`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the matching rules and endpoints. | Endpoints, the three-way rule, tolerance, the reference example. |

### `services/reconciliation/reconciliation_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | HTTP routes of the reconciliation service. | sample, match and match-csv. |
| `config.py` | Settings. | Default tolerance percent. |
| `engine.py` | The three-way match algorithm. | match_unit() and match_all(): evidence selection, variance, royalty shortfall and flags, all in Decimal. |
| `main.py` | Creates the reconciliation FastAPI app. | build_app() and lazy module-level app. |
| `matching.py` | Fuzzy unit-name matching and CSV parsing helpers for messy franchisee exports. | canonical_unit() using rapidfuzz, parse_csv() using pandas. |
| `schemas.py` | Models for rules, unit-periods and results. | Rules, UnitPeriod, UnitResult, MatchRequest, MatchResponse, CsvRequest. |

### `services/reconciliation/tests`

*Reconciliation tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_reconciliation.py` | Tests the match engine against the reference example and CSV input. | $6,550 variance case, clean match, disagreeing sources, CSV happy path and bad CSV. |

### `services/lead/migrations`

*Alembic migrations for the lead database.*

| File | What it does | What it holds |
|---|---|---|
| `env.py` | Alembic environment: connects and compares with lead_service.models. | Online and offline runners; URL from -x url, sqlalchemy.url or LEAD_DATABASE_URL; adds services/lead and services/common to the path itself. |
| `script.py.mako` | Template for new migration files. | Header docstring, revision ids, empty upgrade()/downgrade(). |

### `services/lead/migrations/versions`

*One file per database change.*

| File | What it does | What it holds |
|---|---|---|
| `0001_initial_schema.py` | Migration 0001: leads and events tables with indexes. | upgrade()/downgrade(); indexes for email, created_at, duplicate check and notification retry. |

## infra

*Infrastructure configuration: Docker, nginx, Postgres, WordPress provisioning.*

### `infra/docker`

*Dockerfiles.*

| File | What it does | What it holds |
|---|---|---|
| `service.Dockerfile` | One Dockerfile that builds any Python service, selected with the SERVICE build argument. | Slim Python image, installs requirements.txt, copies services/common and the chosen service, runs uvicorn as a non-root user. |

### `infra/nginx`

*Gateway configuration.*

| File | What it does | What it holds |
|---|---|---|
| `default.conf` | Docker gateway: upstreams (Docker names), PHP-FPM upstream, cache directories and the server block. | Everything else comes from the shared snippets below, so the Docker and local gateways cannot drift. |
| `weam-proxy.conf` | Shared proxy headers included by every /api/v1 location. | Host, client IP, forwarded-for, HTTP/1.1 keep-alive to upstreams, timeouts. |
| `weam-http.conf` | HTTP-level settings shared by every gateway (Docker and the local no-Docker stack): rate-limit zones, compression, proxy cache. | One limit_req zone per traffic type (forms, events, api, sandbox, assistant, pages), 429 as the throttle status, gzip for text, the cache-skip maps (the page cache key ignores the query string, so ?utm_source=..., ?locations=... and random ?x=... all share one cached page; WordPress's own query parameters skip the cache), the note about the micro-cache zone weam_api (declared per environment) that keeps spikes off the Python services, and the status map for theme files ($weam_static_cache_control: a file that was served is cached for a month, a 404 or any error is no-store). Zones are per client IP ($binary_remote_addr). Behind a CDN/load balancer, set the real client IP first (see docs/CAPACITY_PLAN.md). |
| `weam-server.conf` | The server-level rules shared by every gateway: security headers, the /api/v1 routes to the five public services, static-asset caching, WordPress. | Upstream names (lead, calculator, integrations, reconciliation, assistant) that each environment defines; per-route rate limits and connection caps; micro-caching of the two read-only endpoints; long caching only for static files that were really served (a 404 is never cached); the notify service is deliberately NOT routed. |
| `weam-headers.conf` | The one place that owns the gateway's security headers. | nosniff, referrer policy, Permissions-Policy (no camera, microphone, location, payment or USB), Cross-Origin-Opener-Policy, and HSTS (only on HTTPS requests; $weam_hsts is empty on plain HTTP). nginx drops inherited add_header lines in any block that declares its own, so every block that adds headers includes this file again (otherwise static files or cached pages would silently lose them). |
| `weam-php.conf` | Hands .php requests to WordPress (upstream wp_php) and caches anonymous page views at the gateway (the 100,000-visitor protection). | a per-address limit on page requests, fastcgi cache (200/301/302 for 60 s, 404 for 10 s) keyed by path (the query string is ignored), bypassed for logged-in users, previews, admin, login, REST and ?nocache=1; stale-while-revalidate so a slow PHP worker never makes visitors wait; an X-Cache header (HIT / MISS / BYPASS / STALE) for tests and debugging. |
| `local.conf` | Complete nginx.conf for the no-Docker Windows stack. | Loopback upstreams, PHP workers via FastCGI, placeholders filled by scripts/local_stack.py. |

### `infra/postgres`

*Postgres init scripts.*

| File | What it does | What it holds |
|---|---|---|
| `init.sql` | Creates one Postgres database per data-owning service on first start. | CREATE DATABASE lead; (add more as services gain tables). |

### `infra/wordpress`

*WordPress container configuration and provisioning.*

| File | What it does | What it holds |
|---|---|---|
| `bootstrap.sh` | First-run WordPress provisioning script (Docker wpcli container and the local stack). | Waits for the database, wp core install, theme and plugin activation, page creation, front page and permalinks. WP_PATH selects the install. |
| `uploads.ini` | PHP limits for the WordPress container. | upload_max_filesize, post_max_size, memory_limit. |

## scripts

*PowerShell and Python helper scripts for developers.*

### `scripts`

*PowerShell and Python helper scripts for developers.*

| File | What it does | What it holds |
|---|---|---|
| `bootstrap-env.ps1` | Creates the Python virtual environment and installs requirements.txt. | Checks Python 3.11+, makes .venv, upgrades pip, installs requirements.txt, prints the activation command. |
| `check_logos.py` | Audits logos: missing files, approved permission rows, SVG safety, theme copy in sync. | wanted/missing/permission_problems/svg_problems/sync_problems and a main() that exits 1 on any problem. |
| `dev-up.ps1` | Starts the full Docker stack (WordPress, databases, services, mail catcher). | Creates .env from .env.example if missing, runs docker compose up --build, prints the local URLs. |
| `run-service.ps1` | Starts one microservice locally with auto-reload, without Docker. | Sets PYTHONPATH to services/common plus the service, then runs uvicorn from the virtual environment. |
| `sync-logos.ps1` | Copies logos/ into the theme so a non-Docker or production build contains them. | Mirrors logos/tools and logos/company into wordpress/wp-content/themes/weam/assets/logos. |
| `test.ps1` | Runs every automated test (all services plus the shared package). | pytest from the project root using the virtual environment. |
| `wp-bootstrap.ps1` | One-time WordPress setup inside Docker: installs WP, activates the theme and plugin, creates pages. | Runs the wpcli container which executes infra/wordpress/bootstrap.sh. |
| `gen_env.py` | Creates a working .env from .env.example by replacing every change-me with a strong random secret. | generate() and a CLI; keeps HMAC_SECRET = WEAM_HMAC_SECRET and the DB URL password = POSTGRES_PASSWORD; never prints values; never overwrites without --force. |
| `check_env.py` | Audits a .env before you start the stack or deploy. | Flags placeholders, short/default secrets, mismatched linked values, missing variables, and with --production dev-only settings. |
| `local_stack.py` | Runs the whole stack on Windows without Docker. | setup, up, reload, down, status; nginx, PHP workers, WordPress on SQLite, six services, mail sink. Tools live in %USERPROFILE%\weam-tools. |
| `local-stack.ps1` | PowerShell shortcut for local_stack.py. | Passes arguments to the script with the project virtualenv. |
| `smtp_sink.py` | Tiny local mail catcher replacing Mailhog. | SMTP on 1025 and a JSON viewer on 8025 (GET/DELETE /messages). |
| `loadtest.py` | A small load generator for the stress tests that gate every task. | Journeys (home, pages, uncached, calculator GET/POST, catalogue, events, lead, mix), HTTP and in-process modes, percentile report, thresholds, JSON output. |
| `browser_probe.py` | Drives a real headless Chrome through the DevTools protocol so QA can assert what a visitor's browser actually does. | Browser/Page helpers (goto, evaluate, click, press keys, set cookies, screenshot, set viewport, go offline and back), a Probe result with network requests, console errors, loaded fonts, LCP, CLS, horizontal overflow, and audits run inside the page: WCAG contrast of every text node, tap-target size, keyboard focus stops; used by the live QA tests (fonts, components, hero, mobile, accessibility). No extra installs: uses Chrome/Edge and the `websockets` package that uvicorn already brought in. One short-lived browser per run; it is killed afterwards. |
| `check_claims.py` | Reads the claims register and reports which site claims still lack evidence; --launch fails until none do. | parse(), blockers(), main(); a claim on the site must be verified or labelled example/demo. |
| `catalogue_report.py` | Turns the integrations catalogue into docs/INTEGRATION_STATUS.md, the one-page answer to what is really live. | render(), --write, --check (a test fails when the document is stale), validation with the service's own rules. |
| `assistant_eval.py` | Runs the Ask Weam evaluation set against a running site or service, in demo or live mode. | The 50 questions plus 10 open ones, checks for answers, refusals and grounding, a table, counts by mode, exit code 1 on any failure. |
| `analytics_report.py` | Prints the funnel dashboards the team watches: hero completion, CTA split, form completion, calculator use (Task 10.4). | A call to the lead service's /admin/report (internal key from INTERNAL_API_KEY), a readable table, and --json for another tool. Only visitors who accepted usage counts appear. |
| `make_og_image.py` | Draws the 1200x630 picture shown when a page of the site is shared (Open Graph and Twitter card): the boxed, eased and grained look with glass pieces. No browser needed. | Pillow and numpy drawing: an eased gradient, grain, a small glass renderer, the layout, and a size check (under 400 KB). The lettering comes from `og_text_mask.png`. The picture states only the tagline: no number, customer, logo or certificate, so it can never contradict docs/CLAIMS_REGISTER.md. |
| `make_footer_art.py` | Draws the picture at the bottom of every page's footer, `assets/img/footer-trails.webp` (2400 by 1200, about 230 KB): a long exposure of rings of red, white and blue light trails on black with a bright white dollar sign of sparks in the middle and a tiny figure with a long shadow. No browser or stock photo: Pillow and numpy. | A pinhole camera over a ground of concentric rings, a colour ramp from the middle outward, trails drawn as arcs that add up like a long exposure (colours averaged, then given a brightness, so red stays red), a contrast curve on the rings (darker gaps, hotter lights), a dotted floor, the dollar sign made of white sparks on a plate of its own laid over the rings, and a sky of exactly #0D0D0D so the picture has no edge. Seeded, so it writes the same picture every time. `--scale 0.5 --out preview.png` for a quick look. |
| `ease_gradients.py` | Writes the eased gradient tokens of the design system: nine smoothstep stops instead of a straight ramp. | `ease()`, `stops()`, `fade()`, the `TOKENS` table and `render()`. `tests/qa/test_finish.py` re-runs `render()` and requires the same text between the markers in tokens.css. The `ft-*` entries are the home page's footer palette (black boxes, the red and blue bands, the glows). |
| `og_text_mask.png` | The lettering of the share picture (the wordmark, the tagline and the description) as an alpha mask, cut from the version rendered in Schibsted Grotesk and Tinos. | One grayscale PNG, 1200x630, only the text. `make_og_image.py` pastes it in ink over the new background. To change the words, render the lettering again in a browser and replace this file. |
| `seo_audit.py` | Crawls the public pages of a running site and scores each on the checks search engines and AI answer engines care about (Task 10 baseline). | Per-page checks (status, title, description, canonical, social cards, one h1, heading order, image alt text, JSON-LD that parses, viewport, indexable), site checks (robots.txt, sitemap, llms.txt, 404 status, favicon, duplicate titles or descriptions), a score per page and overall, and `--write` to save the result as docs/SEO_BASELINE.md. |
| `backup.py` | Makes, checks, restores and prunes the daily backup of everything that cannot be rebuilt from the repository (Task 11.1): the WordPress database, the lead database and the uploads folder. | One archive per run, weam-backup-<UTC time>.tar.gz, with a manifest (sha256, size and row counts per part). SQLite databases (the local stack) are copied with SQLite's own online-backup call, so a running site is safe to copy; MySQL and PostgreSQL (production) use mysqldump and pg_dump with the password passed in the environment, never on the command line. verify() re-reads the archive and checks every hash; restore() unpacks into a folder you name (it never writes over a live site); drill() = verify + restore + database integrity check + row counts compared with the manifest, in a temporary folder that is deleted afterwards; prune() keeps 30 days and always keeps the newest archive. The archive holds personal data (leads): store it encrypted, outside the web server, with its own access list (docs/SECURITY.md). |
| `scan_secrets.py` | Looks through the repository for credentials that must never be committed (Task 11.2). Runs in CI and by hand: it prints where, never what. | RULES (private key blocks, cloud/Slack/GitHub/Anthropic/OpenAI-style/Stripe/HubSpot/Google keys, JWTs, a literal password or secret assigned in a config or code line), the allowances (placeholder values such as dev-*, change-me, <...>, ${...}; lines marked `secret-scan: allow`; files that only hold fake examples), scan_text()/scan_repo(), a check that a real .env exists only as an ignored file, and leaked_env_values(): no value from the real .env appears in any other file. Findings show file, line and rule; the matched text is never printed. |

## tests

*Cross-service tests.*

### `tests`

*Cross-service tests.*

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Explains the cross-service test layers and how to run them. | Unit tests live next to each service; this folder holds end-to-end smoke tests. |

### `tests/e2e`

*End-to-end smoke tests against the running stack.*

| File | What it does | What it holds |
|---|---|---|
| `test_gateway_smoke.py` | Smoke test of the real stack through the gateway. | Calculator round trip, catalogue availability, lead submission. |

### `tests/qa`

*Cross-cutting QA tests: environment, conventions, static checks of PHP/JS/CSS/nginx, security and capacity guards.*

| File | What it does | What it holds |
|---|---|---|
| `conftest.py` | Pytest fixtures for the cross-cutting QA tests. | `root` and `repo_files` session fixtures built on qa_helpers. |
| `qa_helpers.py` | Shared helpers for the cross-cutting QA tests (importable as `qa_helpers`). | ROOT path, repo file walker that skips caches and the virtualenv, small text helpers, a signed-in WordPress session for live tests of draft pages, WP-CLI, find_php() (the one place that knows where PHP is, so a test never hard-codes a Windows-only path), and page_data() (the site's page text as PHP itself reads it). |
| `test_environment.py` | Proves the Python environment is reproducible (Task 0.1). | Interpreter version, every requirements.txt pin installed and satisfied, every service app builds and answers /health. |
| `test_repo_conventions.py` | Keeps docs and code from drifting apart. | FILE/DOES/HOLDS header on every code file, FILE_GUIDE completeness, ENV_VARIABLES completeness, logo checklist vs catalogue. |
| `test_governance.py` | Verifies the governance files and git hygiene (Task 0.2). | CODEOWNERS coverage, CI gates, branch-naming doc, PR template, secrets never tracked. |
| `test_secrets.py` | Acceptance tests for Task 0.3. | Generator and auditor behaviour, consistency rules, no secret printed, example file hygiene. |
| `test_local_stack.py` | Tests the no-Docker tooling and that both gateways share behaviour. | Template rendering, shared snippets, rate-limit zone rules, nginx -t on both configs, SMTP sink round trip. |
| `test_loadtest_tool.py` | Tests the load generator and uses it as a fast capacity guard. | Percentile maths, report accounting, small in-process bursts per service with zero errors. |
| `test_fonts.py` | Tests that fonts are self-hosted, licensed, preloaded and really used by the browser. | Static checks on files and CSS plus live Chrome checks: zero third-party hosts, Anton and Montserrat loaded, immutable caching. |
| `test_logos.py` | Tests the logo pipeline: permission register, SVG safety, theme sync, name consistency, PHP lookup, footer line, live fallbacks. | Audit-script unit tests on throw-away folders, repository guards, PHP CLI test, live SVG sandbox and text-fallback checks. |
| `test_components.py` | Tests the component pass: contrast table, button states, focus and hover, keyboard order, style guide, live three-width audits. | Token contrast maths, focus/skip-link/tab-order rules, style-guide coverage of every component class, Chrome audits for overflow, contrast, tap targets, hover. |
| `test_hero.py` | Tests the Hero v2 section: scene data, five-stage timings, no replay, reduced motion, screen-reader and keyboard behaviour, phone layout, funnel events. | Static scene/markup checks, tracking.js under Node, live Chrome runs at 1440/390/320, an end-to-end hero to lead funnel read back through the service. |
| `test_glass.py` | Guards the liquid glass round: the boxed hero, no generic glow, four fact pills in a 2 by 2 grid, no gap under the shorter headline, the glass header with a plus and a peek on every link, the home colour boxes, and the contrast of text on glass. | Offline file checks, the nav rendered by PHP itself, and WCAG arithmetic against the worst colour that can be behind each glass (the statement, the pills, the header pill, the dark plan cards), read from the eased tokens. |
| `test_finish.py` | Guards the finishing round: eased gradients and grain, no glow, tinted shadows, one hue per colour, no hairlines, concentric corners, the type floor, slashed zeros, svh, nothing sideways, the focus ring, one-line buttons, words for status, the load order, group fades, the 24 fps guard, one left edge, the design system, and the share tags and picture. | Offline file checks and arithmetic only. |
| `test_footer.py` | Guards the footer: brand, three columns, small print and picture in order, every colour a token and every grey at 10 to 1 on the black, the coloured sign on its own plate and the rings' contrast curve, the card edge to edge with no maximum width, one divider and nothing that moves, the picture's size and weight, and the old chart band gone. | Offline checks of the markup, the CSS, the tokens, the generator's black and the WebP header. |
| `test_home_palette.py` | Guards the home page's own world: home.css and home.js load on the front page only, every selector starts with `.home`, the footer is exactly as it was (a picture on its own), no surface has a gradient and nothing is outlined, every line is the footer's divider colour, every text and fill pair reads at 4.5 to 1 or better, nothing loops in CSS and the two script loops stop off screen and for reduced motion, and the dot field, the serif marquee, the closing slab and the back-to-top ring are what they should be. | Offline checks of files and arithmetic. Also checks that the shared `:root` tokens are still the owner's yellow, brown and cream, so no other page changed. |
| `test_plans.py` | Guards the two plan pages: the funnel order, the scenes, the arithmetic printed in the page against the arithmetic in the scripts, the claims register rows, and the staged entrance. | Offline file checks, the templates rendered by PHP itself and a port of the model to Python. |
| `test_redesign.py` | Tests the weam|FinanceOS redesign: no dash characters, the brand lockup, service wording, no old palette or fonts, Home card first in the Sections navigator, the back-to-top link, both plan pages as funnels, no team section, every image space listed in the brief, and a CSS rule for every class a template prints. | Offline checks that read the theme files and run PHP for the data, so they run on CI too. |
| `test_redesign_cards_footer.py` | Guards the third redesign round: three lead services first, huge postcards with empty outlines behind them, no word highlighting, and the drawings in the image spaces. | Offline checks that run PHP to print the partials and read CSS and JS as text, so they run on CI too. |
| `test_content.py` | Tests the home content layer: forbidden claims, buzzwords, register vs copy numbers, calculator vs headline, tabs, FAQ JSON-LD, wp-admin editing with fallbacks, link crawler. | Static scans, check_claims tests, live Chrome tab tests, WP-CLI edit-and-revert tests, internal-link and anchor crawl, legacy redirects. |
| `test_forms.py` | QA for the two lead forms: markup, accessibility, errors, success, prefill, campaign tags, signed route, 10-second email path, abuse limits. | Static checks, PHP-vs-Python HMAC test, live API tests on own loopback addresses, live Chrome tests, 50-post burst. |
| `test_calculator_ui.py` | QA for the calculator page: caching at the gateway, live browser journeys, failures, shared links, accessibility. | Static checks, gateway cache tests, 20 Chrome journeys at four widths. |
| `test_integrations_wall.py` | QA for the connector wall and connector pages: they must say only what is true. | Static checks, wall equals catalogue, no sync mode or links while nothing is live, filtering in Chrome, fixtures for a live connector, every way of not being verified, service down. |
| `test_product_pages.py` | QA for Phase 7: six product pages built from content, and the royalty sandbox on a public site. | Static checks, gateway sample/rate-limit/size checks, page anatomy and content-edit tests, live Chrome sandbox journeys, matrix filter, sticky bar, tap targets and contrast at four widths. |
| `test_assistant_widget.py` | QA for Phase 8 on the website side: the Ask Weam widget, its switch, the gateway limits and consistency with the sandbox. | Static checks, gateway limit tests, live Chrome journeys with the widget switched on by WP-CLI. |
| `test_inner_pages.py` | QA for Phase 9 (Tasks 9.1 and 9.2): the full sitemap, a unique title and description on every page, the menus, no orphan pages, the case-study permission gate, and the phone menu. | Static checks on the page text (lengths, no unverified claim, no duration or price, links), on the templates (no inline style, menus come from one helper) and on the plugin (permission gate, settings documented); live checks that crawl every page through the gateway; and live Chrome journeys for the phone menu at three widths. |
| `test_consent.py` | QA for Task 10.4: nothing is counted, stored or sent until the visitor accepts, in every region, and the choice banner is usable by everyone. | Static checks on the scripts (storage and sending only behind the consent answer, Google Analytics only behind a valid id and "granted"), and live Chrome journeys: a first-time visitor sees equal Accept and Decline buttons and nothing is sent or stored; Accept starts the counts; Decline keeps them off and clears keys; the footer link reopens the choice and withdrawing stops everything; Global Privacy Control means "no" without a banner; the same behaviour in four regions (browser language, time zone and header); keyboard use; 320 px layout; the optional Google Analytics id loads only after Accept and stops on withdrawal. |
| `test_seo.py` | QA for Phase 10 Tasks 10.1 to 10.3: technical SEO, structured data and the files that help search and AI answer engines (robots.txt, sitemap, llms.txt). | Static checks (answer-first paragraphs are 40 to 60 words, nothing claims a rating or price in markup, the share picture is 1200x630 and small) and live checks through the gateway: one canonical link per page without query strings, social cards, noindex on 404 and search, robots.txt under all three AI policies, a sitemap that lists only public pages, llms.txt, 301 redirects without loops, the favicon, JSON-LD that parses and says only what the page shows, and the 404 page. |
| `test_backup.py` | Tests the backup tool (Task 11.1): a backup must restore, damage must be noticed, old archives must go, and passwords must never appear on a command line. | A real round trip with two SQLite databases and an uploads folder (backup, verify, restore, drill), a database that is being written while it is copied, tampered and truncated archives, a hostile archive with ../ paths, restore refusing a non-empty folder, 30-day pruning that keeps the newest archive and ignores other files, the mysqldump and pg_dump command lines (password only in the environment), a missing client tool, and a drill on the real local WordPress database when the local stack exists. |
| `test_ci_portability.py` | Keeps "green on the developer's Windows laptop" from drifting away from "green on the Linux CI runner". | find_php() looks at PATH first, then the portable copy, then gives up politely; page_data() skips (never crashes) when PHP is absent; no test file names the laptop-only PHP path itself; the CI python job provides PHP and a PostgreSQL service so those tests run instead of silently skipping. Born from the first GitHub Actions run, where six tests crashed because they hard-coded ~/weam-tools/php/php.exe. |
| `test_input_bounds.py` | Reviews every request model of the six services for bounds (Task 11.2): no text, list or object a caller can make as big as they like. | A walk over the pydantic models that accept input (found by name per service), failing on a string without max length or pattern, a list without max length, a number without limits, or a free-form object; plus live posts of oversize, wrong-type, null and nested payloads to each public POST route, which must answer 4xx (never 5xx) and stay fast. |
| `test_scan_secrets.py` | Tests the secrets scanner (Task 11.2): it must catch real-looking credentials, ignore placeholders, and never print what it found. | One fake credential per rule (built from pieces at run time so this file does not trip the scanner itself), placeholder and marker allowances, the relaxed generic rules in test folders, the .env leak check on a temporary repository, and a full scan of this repository that must pass. |
| `test_security.py` | Acceptance tests for Phase 11 (security, privacy, compliance): the gateway headers, the Content-Security-Policy, sign-in and admin protection, private user names, the two CI security jobs, the privacy notice, and the owner-and-evidence table for every sentence on the Security page. | Static checks of the nginx snippets, the policy class, the hardening plug-in and the CI files; live header checks on every kind of route; the policy in all three modes with the Google Analytics and booking hosts added only when configured; a real Chrome crawl of every public page and interaction that must raise zero policy violations (with a control that proves the browser would report one); the sign-in rate limit; the blocked lead admin routes; and the claims-table test that fails when the page gains a statement nobody owns. Live tests need GATEWAY_URL (and Chrome for the browser ones); WordPress settings are changed through WP-CLI and always put back. |

## .github

*GitHub configuration.*

### `.github/workflows`

*CI pipelines.*

| File | What it does | What it holds |
|---|---|---|
| `ci.yml` | GitHub Actions pipeline: lint, type-check and test on every push and pull request. | Python 3.12 job running ruff, mypy and pytest (including the QA guard tests) with PHP and a PostgreSQL service so the PHP-reading and migration tests run instead of skipping, and failed tests are written to the run as annotations; a security job (pip-audit on the requirements, the secrets scan), a migrations job (alembic upgrade head + migration tests on a Postgres service), a PHP syntax check of the theme and plugin, and a Node job that runs the front-end (JavaScript) tests. |

### `.github`

| File | What it does | What it holds |
|---|---|---|
| `CODEOWNERS` | Routes every pull request to the people who own the touched area. | Theme and plugin -> WordPress owners, services and tests -> Python owners, infra and CI -> ops. Placeholder teams until the remote exists. |
| `pull_request_template.md` | Pre-filled pull request description with the project's gates. | Checklist: tests, docs updated, claims register, two-CTA rule, no secrets or unlicensed logos. |
| `dependabot.yml` | Asks GitHub to open pull requests when a dependency has a new or fixed release (Task 11.2). | Weekly checks for the Python packages (requirements.txt), the GitHub Actions used by CI and the Docker base images; security fixes arrive as soon as they are published. |

## Folders without files yet

* `services/assistant//`: Assistant service: the 'Ask Weam' AI Q&A widget. Runs on built-in demo data by default, on an LLM when an API key is set.
* `services/assistant/assistant_service//`: assistant_service Python package.
* `services/calculator//`: Calculator service: the leakage and hours-saved estimate behind the home-page calculator.
* `services/calculator/calculator_service//`: calculator_service Python package.
* `services/common//`: Shared Python package imported by every service (settings base, logging, app factory, security helpers, DB helper).
* `services/common/weam_common//`: The importable weam_common package.
* `services/integrations//`: Integrations service: serves the connector catalogue shown on the logo wall and integrations page.
* `services/integrations/integrations_service//`: integrations_service Python package.
* `services/lead//`: Lead service: receives Book a call and Request a pilot submissions and CTA events, stores them, triggers notifications.
* `services/lead/lead_service//`: lead_service Python package.
* `services/notify//`: Notify service: internal-only service that emails the team and the lead, and posts to Slack. Not exposed through the gateway.
* `services/notify/notify_service//`: notify_service Python package.
* `services/reconciliation//`: Reconciliation service: the three-way royalty match (franchisee report vs job system vs deposits). Demo sandbox now, core product engine later.
* `services/reconciliation/reconciliation_service//`: reconciliation_service Python package.
* `wordpress/wp-content/mu-plugins//`: Must-use plugins (always on).
* `wordpress/wp-content/plugins/weam-core//`: Weam Core plugin: settings, post types, shortcodes, signed proxy, schema.
* `wordpress/wp-content/themes/weam//`: The Weam WordPress theme (Hero v2 design).
