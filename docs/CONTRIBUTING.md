# Contributing

## Branches
`main` is always releasable and protected (require the `ci` workflow). Work on short-lived branches:

| Prefix | Use | Example |
|---|---|---|
| `feat/` | new behaviour | `feat/calculator-range` |
| `fix/` | bug fix | `fix/events-rate-limit` |
| `content/` | copy, claims, FAQ, page text only | `content/faq-security` |
| `chore/` | tooling, docs, dependencies | `chore/ci-mypy` |

Commits: imperative subject under 72 characters, body explains *why*. One logical change per commit.

## Before you open a pull request
```powershell
.\.venv\Scripts\Activate.ps1
.\scripts\test.ps1                      # all tests
ruff check services scripts tests       # lint
mypy services                           # types
```
The PHP files need `php -l`; CI does it. Locally use the portable PHP described in `PROJECT_MEMORY.md`.

## Rules that are tested
`tests/qa/test_repo_conventions.py` fails the build when a code file has no `FILE/DOES/HOLDS` header, a file is missing from `FILE_GUIDE.md`,
or an environment variable is missing from `ENV_VARIABLES.md`. Keep the docs in the same pull request as the code.

## Ownership
See `.github/CODEOWNERS`: theme/plugin -> WordPress owners, services -> Python owners, infra and CI -> ops.
