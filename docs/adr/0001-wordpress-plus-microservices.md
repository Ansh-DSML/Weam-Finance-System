# ADR 0001: WordPress front end with Python microservices behind one gateway

**Status:** accepted

**Context.** Marketing needs to edit pages freely. The product needs testable finance logic (royalty matching, estimates) that will later become the real product API. The team has chosen WordPress.

**Decision.** WordPress (custom theme + one plugin) serves all pages. Business logic lives in small FastAPI services. nginx fronts both on one origin.

**Alternatives.** (a) Logic in a WordPress plugin: fast to start, but hard to test and impossible to reuse for the product. (b) Headless WordPress + Next.js: better front-end tooling, but a second stack to run for a site this size. (c) One monolithic Python API: simpler, but loses independent deployment for the AI and reconciliation parts.

**Consequences.** Two languages (PHP, Python) and a gateway to operate. In return: marketing autonomy, typed and tested logic, a path from demo to product. Revisit if the PHP surface grows beyond the theme and one plugin.
