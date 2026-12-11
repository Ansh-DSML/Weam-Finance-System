# Skills playbook

Your uploaded list (`website-building-skills.md`) has about 200 skills. Below is the subset that fits **this** project (WordPress theme + Python services), by phase.
Run a skill by typing `/skill-name` in Claude Code inside the project folder. Always read its output before accepting changes.

| Phase | Run, in this order | Why |
|---|---|---|
| 0 Foundations | `/office-hours`, `/site-architecture`, `/product-marketing`, `/constraint-driven-development` | confirm scope; create the context file other skills read |
| 1 Brand | `/design-consultation`, `/brandkit`, `/high-end-visual-design`, `/minimalist-ui` | tokens and polish; keep the Hero v2 palette |
| 2 Hero | `/design-html`, `/make-interfaces-feel-better`, `/browser-testing-with-devtools` | refine HTML/CSS; check in DevTools. Use `/gsap-timeline` only if you replace CSS animation |
| 3 Home sections | `/copywriting`, `/copy-editing`, `/marketing-psychology`, `/cro`, `/dataviz` | copy and proof objects |
| 4 Leads | `/signup`, `/api-and-interface-design`, `/security-and-hardening`, `/test-driven-development` | forms and API |
| 5 Calculator | `/free-tools`, `/cro`, `/ab-testing` | the calculator as a lead tool |
| 6 Integrations | `/seo-programmatic`, `/schema` | one page per live connector |
| 7 Product pages | `/frontend-ui-engineering`, `/dataviz`, `/ui-component-libraries` | sandbox UI |
| 8 Assistant | `/api-and-interface-design`, `/doubt-driven-development` | guardrails and evaluation |
| 9 Inner pages | `/site-architecture`, `/seo-content`, `/copywriting` | sitemap pages |
| 10 SEO / GEO | `/seo-audit`, `/seo-technical`, `/seo-schema`, `/seo-sitemap`, `/ai-seo`, `/geo-audit`, `/geo-llmstxt`, `/analytics` | search and AI-search readiness |
| 11 Security | `/security-and-hardening`, `/cso`, `/security-review` | review before launch |
| 12 QA | `/qa`, `/browse`, `/benchmark`, `/performance-optimization`, `/design-review` | test and fix |
| 13 Launch | `/setup-deploy`, `/shipping-and-launch`, `/land-and-deploy`, `/canary`, `/observability-and-instrumentation` | deploy and watch |

## Use with care

* `/design-shotgun`, `/gpt-taste`, `/stitch-design-taste`, `/industrial-brutalist-ui`, `/redesign-existing-projects`: they restyle. Useful for exploring, but the approved look is Hero v2; do not let them overwrite `tokens.css` without review.
* `/imagegen-frontend-web`, `/image-to-code`: fine for reference images; generated code must be rewritten into the theme's template parts, not pasted in.
* Frontend skills that assume React/Next.js (`/gsap-react`, `/ui-component-libraries` for React kits): this site is PHP templates + plain JS; use them for ideas only.
* `/brag`, `/product-launch-video`, `/hyperframes`: marketing videos; optional after launch.
* Never let any skill add a third CTA, third-party logos you have no permission for, or unverified claims (see `CLAIMS_REGISTER.md`).

## Context to give each skill

Point it at: `docs/CONVERSION_STRATEGY.md`, `docs/DESIGN_SYSTEM.md`, `docs/HERO_V2_SPEC.md`, and say "WordPress theme in `wordpress/wp-content/themes/weam`, services in `services/`".
