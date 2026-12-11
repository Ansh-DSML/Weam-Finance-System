# Weam Finance Platform

Marketing site and product-demo backend for **Weam**: automated royalty reconciliation, live collection and finance tooling for
multi-location and franchise brands.

* **Front end:** WordPress (custom theme `weam` + plugin `weam-core`). Landing page = the approved **Hero v2** (coral / butter / white, Anton + Montserrat).
* **Back end:** six small Python (FastAPI) services behind an nginx gateway on one origin: `/` is WordPress, `/api/v1/<service>/` is a service.
* **Two calls to action only:** *Book a call* and *Request a pilot*.

## Quick start (Windows)

```powershell
# 1. Python environment (already done if Setup-Weam.ps1 ran)
.\scripts\bootstrap-env.ps1
.\.venv\Scripts\Activate.ps1

# 2. tests (no Docker needed)
.\scripts\test.ps1

# 3. run one service without Docker
.\scripts\run-service.ps1 -Name calculator        # http://localhost:8002/docs

# 4. full stack with Docker Desktop
Copy-Item .env.example .env                        # then change every "change-me"
.\scripts\dev-up.ps1                               # http://localhost:8080
.\scripts\wp-bootstrap.ps1                         # one time: installs WP, theme, plugin, pages
```

## Where things are

| Path | What |
|---|---|
| `wordpress/wp-content/themes/weam` | Theme: hero, home sections, page templates, CSS/JS |
| `wordpress/wp-content/plugins/weam-core` | Plugin: settings, post types, shortcodes, signed proxy, schema |
| `services/*` | Python microservices (lead, calculator, integrations, reconciliation, assistant, notify) + `common` |
| `logos/` | `tools/` (third-party logos) and `company/` (weam logo). Checklist in `logos/tools.txt` |
| `infra/` | Dockerfile, nginx gateway, Postgres init, WordPress bootstrap |
| `scripts/` | PowerShell helpers and `check_logos.py` |
| `docs/` | Everything written down (below) |

## Docs

1. [FILE_GUIDE.md](docs/FILE_GUIDE.md): what every file and folder does and holds
2. [EXECUTION_PLAN.md](docs/EXECUTION_PLAN.md): phases, tasks, subtasks, checklists, variables, connections
3. [ARCHITECTURE.md](docs/ARCHITECTURE.md): how the pieces fit and why
4. [CONVERSION_STRATEGY.md](docs/CONVERSION_STRATEGY.md): funnel, page structure, merged with the other AI's structure
5. [HERO_V2_SPEC.md](docs/HERO_V2_SPEC.md): the landing hero, stage by stage
6. [DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md): colours, type, components
7. [API_CONTRACTS.md](docs/API_CONTRACTS.md): every endpoint
8. [ENV_VARIABLES.md](docs/ENV_VARIABLES.md): every variable and who reads it
9. [CLAIMS_REGISTER.md](docs/CLAIMS_REGISTER.md): every number and claim that must be verified before launch
10. [SKILLS_PLAYBOOK.md](docs/SKILLS_PLAYBOOK.md): which Claude Code skills to run in which phase

## Status

Scaffold complete and tested (service unit tests, PHP syntax, lint). Not yet done: real logos, real copy sign-off, Docker stack run on your machine,
production hosting. See the plan for the order.
