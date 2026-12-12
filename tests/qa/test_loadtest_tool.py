"""
FILE: tests/qa/test_loadtest_tool.py
DOES: Tests the load generator itself and uses it as a fast capacity guard in the normal test run (Task 0.4 stress gate).
HOLDS: Percentile maths, report accounting, a small in-process run per stateless service that must have zero errors and sane latency.
"""
import asyncio

import httpx
import pytest
from qa_helpers import load_script

lt = load_script("loadtest")


def test_percentiles():
    vals = [float(i) for i in range(1, 101)]
    assert lt.Report.pct(vals, 50) == pytest.approx(50.5, abs=1)
    assert lt.Report.pct(vals, 99) >= 99
    assert lt.Report.pct([], 95) == 0.0


def test_report_counts_errors_and_statuses():
    rep = lt.Report(users=3, concurrency=1, seconds=2.0, samples=[("a", 200, 10.0), ("a", 500, 30.0), ("b", 0, 5.0), ("b", 429, 1.0)])
    assert rep.total == 4 and rep.rps == 2.0
    assert rep.error_rate() == 0.75
    assert rep.error_rate(allowed=(429,)) == 0.5
    s = rep.summary()
    assert s["statuses"] == {"0": 1, "200": 1, "429": 1, "500": 1}


def test_run_executes_one_journey_per_virtual_user():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"ok": True})

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://x") as c:
            return await lt.run(c, lt.JOURNEYS["mix"], users=25, concurrency=5)

    rep = asyncio.run(go())
    assert rep.total >= 25 * 7                         # home + catalogue + 3 calculator + 2 events per user
    assert {"home", "catalogue", "calculator", "events"} <= set(rep.per_name())


@pytest.mark.parametrize("scenario,users,p95", [("calculator", 1500, 3000), ("catalogue", 800, 3000), ("reconciliation", 100, 5000),
                                                 ("assistant", 600, 3000), ("events", 600, 3000), ("lead", 300, 5000)])
def test_in_process_service_survives_a_burst_with_zero_errors(scenario, users, p95):
    async def go():
        client = lt.build_asgi_client(scenario)
        async with client:
            return await lt.run(client, lt.JOURNEYS[scenario], users=users, concurrency=100)

    rep = asyncio.run(go())
    s = rep.summary()
    assert rep.error_rate() == 0.0, s["statuses"]
    assert max(v["p95"] for v in s["per_request"].values()) < p95
