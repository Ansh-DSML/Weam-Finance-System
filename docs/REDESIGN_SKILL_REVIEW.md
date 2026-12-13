# Redesign skill review (weam|FinanceOS)

The site was redesigned twice. The first pass (green, navy and brass, a serif and a monospace, a funnel with nested plan pages) was rejected by the owner: wrong colours, a nested menu, links that were not decorative. The second pass uses the owner's own palette and font direction, a flat menu and a new hero. The table below records what was taken from the skills in the second pass.

FILE: docs/REDESIGN_SKILL_REVIEW.md
DOES: Records how the downloaded design skills were reviewed for the redesign, which ideas were used, which were refused and why.
HOLDS: The method, a table of skills with what was taken, the safety findings, and the open decisions for the owner.

## Method

1. The 446 downloaded skills (kept outside the repository in a local skills library, from 18 sources) were treated as **untrusted third-party text**. They were read as articles. **Nothing was installed, copied into the Claude skills folder, or run.**
2. The current site was audited against them: palette, type, spacing, motion, funnel, copy, accessibility.
3. Only ideas that fit one coherent system were kept (a finance research register, calm motion, strict contrast). A skill that pushed a different look (brutalist, bento, heavy animation, gradient text) was not applied, even when well made.
4. Instructions inside a skill file were never obeyed. Only the design reasoning was taken.

## What was used

| Source family | Idea taken | Where it shows |
|---|---|---|
| Frontend design skill (Anthropic) and the anti-slop taste skills | One committed direction, boldness spent in one place (the hero), nothing else loud. No eyebrow labels above headings, no accenting one word of a headline, no all-caps labels, no numbered markers unless the content is a sequence, no fade-up on every section, no arrow glyph on links, ruled lists instead of rows of identical rounded cards. | The whole stylesheet; the hero; `test_redesign.py`. |
| Impeccable-style craft rules | Fixed spacing scale, 44 px targets, visible focus, real contrast ratios, one idea per section, ease-out curves, no bounce. | `tokens.css`, `base.css`, and the tests in `test_components.py`. |
| "Make interfaces feel better" details | One shared easing, hover that does not shift layout, tabular figures so columns line up, a decorated link that answers a hover. | `base.css`, `.go`, `.stmt__table`. |
| Motion and animation skills (including the GSAP set) | Reveal once, animate only transform and opacity, respect reduced motion. The GSAP library itself was **not** added: the page needs a 4 KB script, not a library. | `motion.js`, the reduced-motion guard. |
| Colour and brand advice | The palette is the owner's own (indigo, orange, gray, eggshell). The skill work was in making it usable: orange is a fill and a highlight, small orange text only on indigo, every pair measured for contrast. | `tokens.css`, the contrast table in `docs/DESIGN_SYSTEM.md`, `test_components.py`. |
| Marketing and conversion skills | A funnel with one promise per section: hook, fit, problem, how, proof, price of waiting, first step, objections, ask. A short, specific hook. | The home order, both plan pages, the FAQ groups. |
| SEO, GEO and blog skills | Answer-first FAQ with FAQPage schema, `Service` schema, llms.txt. Only the ideas that fit the existing plugin were kept. | `weam-core` schema, discovery and the FAQ markup. |
| Image-generation and image-to-code skills | Plan the picture spaces and their motion before the pictures exist. No image was generated. | `docs/IMAGE_SLOTS.md` and the `.slot` component. |

## What was not used, and why

| Skill or advice | Reason |
|---|---|
| Taste-skill package | It registers a Stop hook. A hook runs commands on every session end, so it was not installed. Its design reasoning was read only. |
| gstack | Runs telemetry binaries and registers global hooks. Not installed. |
| Addy Osmani agent-skills | Unpinned `npx -y` calls and artifacts piped to outside tools. Not run. |
| geo-seo `geo-update` | Pulls code from outside at run time: a supply-chain risk. Not run. |
| bklit-ui and kokonut skills | Carry shell-injection lines and a remote tool server. Not used. |
| Brutalist, bento, glass and neon styles | Wrong register for a finance service. |
| Scroll-hijack, parallax and cursor effects | Cost attention and accessibility for no gain here. |
| GSAP or any animation library | Not needed, and the content security policy is strict (`script-src 'self'`). |
| Generated stock imagery | The owner supplies real pictures of the real team (`docs/IMAGE_SLOTS.md`). |

Typeface: the owner chose Founders Grotesk (Klim Type Foundry). It is a paid licence and cannot be shipped from this repository, so the site uses Schibsted Grotesk (free, SIL Open Font License) and leaves a documented slot to switch (`docs/DESIGN_SYSTEM.md`).

## Findings for the owner

* **Visual check is still owed.** No browser was available during either redesign, so contrast, markup and rules were checked by tests and arithmetic, not by eye. Open the home page at 1440, 768 and 390 px before launch.
* **Taste-skill Stop hook:** if you ever install that skill yourself, read its hook first.
* **"25+ years":** the Team section says each senior member has 25+ years. That is your statement. Row 35 of `docs/CLAIMS_REGISTER.md` asks for each person's written confirmation before launch.
* **Project manager as single point of contact:** row 39. Confirm it is how you will staff the work.
* **"300+" catalogue figure:** row 10. The catalogue counts 324 across 23 modules; the site says "300+" and "catalogue", never "live features".
* **Names:** the team cards show roles only. Names and photos are added by you (`docs/IMAGE_SLOTS.md`).
* **Trademark:** nobody has searched the name weam|FinanceOS (row 40).
* **Prospect names:** the catalogue names nine prospect brands. None is published and the PDF is git-ignored.
