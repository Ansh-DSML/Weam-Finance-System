# tests

* Per-service unit tests: `services/<name>/tests/` (run all with `scripts/test.ps1`).
* `e2e/test_gateway_smoke.py`: needs the Docker stack up. Set `GATEWAY_URL=http://localhost:8080` and run `pytest tests/e2e`.
  It is skipped automatically when the variable is not set.
