"""
FILE: tests/qa/test_environment.py
DOES: Proves the Python environment is reproducible: right interpreter, every pinned library
      installed at (or above) the tested minimum version, every service importable.
HOLDS: Task 0.1 acceptance tests.
"""
import importlib
import re
import sys
from importlib import metadata

import pytest
from packaging.requirements import Requirement
from qa_helpers import read

SERVICES = ["lead", "calculator", "integrations", "reconciliation", "assistant", "notify"]


def _requirements() -> list[Requirement]:
    reqs = []
    for line in read("requirements.txt").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            reqs.append(Requirement(line))
    return reqs


def test_python_is_311_or_newer():
    assert sys.version_info >= (3, 11)


@pytest.mark.parametrize("req", _requirements(), ids=lambda r: r.name)
def test_requirement_installed_and_satisfied(req):
    try:
        version = metadata.version(req.name)
    except metadata.PackageNotFoundError:
        pytest.fail(f"{req.name} from requirements.txt is not installed in this environment")
    assert req.specifier.contains(version, prereleases=True), f"{req.name} {version} violates {req.specifier}"


@pytest.mark.parametrize("name", SERVICES)
def test_service_app_factory_importable_and_healthy(name):
    from fastapi.testclient import TestClient

    mod = importlib.import_module(f"{name}_service.main")
    assert callable(mod.build_app)
    if name == "lead":
        from lead_service.config import Settings

        app = mod.build_app(Settings(database_url="sqlite://"))
    else:
        app = mod.build_app()
    r = TestClient(app).get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok", "service": name}
    assert re.fullmatch(r"[0-9a-f]{32}|.+", r.headers["x-request-id"])


def test_common_package_importable():
    import weam_common
    from weam_common import app_factory, config, db, logging, security  # noqa: F401

    assert weam_common.__version__
