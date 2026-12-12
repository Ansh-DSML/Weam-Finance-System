"""
FILE: tests/qa/test_repo_conventions.py
DOES: Guards the project's own rules so documentation never drifts from the code.
HOLDS: Every code file has a FILE/DOES/HOLDS header, every file is listed in docs/FILE_GUIDE.md,
      every environment variable the services read is documented in docs/ENV_VARIABLES.md, and
      the logo checklist matches the integrations catalogue.
"""
import importlib
import json
import re

import pytest
from qa_helpers import ROOT, read, rel, walk_repo

HEADER_SUFFIXES = {".py", ".php", ".js", ".css", ".sh", ".ps1", ".yml", ".conf", ".sql", ".ini", ".toml"}
HEADER_EXEMPT = {".gitkeep"}


def _code_files():
    return [p for p in walk_repo() if p.suffix in HEADER_SUFFIXES and p.name not in HEADER_EXEMPT]


@pytest.mark.parametrize("path", _code_files(), ids=rel)
def test_code_file_has_file_does_holds_header(path):
    head = path.read_text(encoding="utf-8")[:900]
    assert "FILE:" in head and "DOES:" in head and "HOLDS:" in head, f"{rel(path)} lacks the FILE/DOES/HOLDS header"


def _guide_paths() -> set[str]:
    folder, found = "", set()
    for line in read("docs/FILE_GUIDE.md").splitlines():
        h = re.match(r"^### `([^`]+)`", line)
        if h:
            folder = "" if h.group(1) == "(project root)" else h.group(1)
            continue
        row = re.match(r"^\| `([^`]+)` \|", line)
        if row and row.group(1) != "File":
            found.add(f"{folder}/{row.group(1)}" if folder else row.group(1))
    return found


def test_every_file_is_documented_in_file_guide():
    guide = _guide_paths()
    actual = {rel(p) for p in walk_repo()}
    missing = sorted(actual - guide)
    assert not missing, "files missing from docs/FILE_GUIDE.md:\n  " + "\n  ".join(missing)


def test_file_guide_has_no_ghost_entries():
    actual = {rel(p) for p in walk_repo()}
    ghosts = sorted(g for g in _guide_paths() if g not in actual and not (ROOT / g).exists())
    assert not ghosts, "FILE_GUIDE lists files that do not exist:\n  " + "\n  ".join(ghosts)


def _env_names() -> set[str]:
    names: set[str] = set()
    modules = ["weam_common.config"] + [f"{s}_service.config" for s in
                                        ["lead", "calculator", "integrations", "reconciliation", "assistant", "notify"]]
    for m in modules:
        mod = importlib.import_module(m)
        cls = getattr(mod, "Settings", None) or mod.CommonSettings
        prefix = cls.model_config.get("env_prefix", "")
        for fname, field in cls.model_fields.items():
            alias = field.validation_alias
            names.add(str(alias) if alias else f"{prefix}{fname}".upper())
    return names


def test_every_setting_is_documented_in_env_variables():
    doc = read("docs/ENV_VARIABLES.md")
    tokens = set(re.findall(r"`([A-Z][A-Z0-9_]+)`", doc))
    missing = sorted(n for n in _env_names() if n not in tokens)
    assert not missing, f"undocumented variables (add to docs/ENV_VARIABLES.md): {missing}"


def test_every_documented_variable_appears_in_env_example_or_is_marked_optional():
    example = read(".env.example")
    doc = read("docs/ENV_VARIABLES.md")
    documented = set(re.findall(r"^\| `([A-Z][A-Z0-9_]+)`", doc, re.M))
    in_example = set(re.findall(r"^([A-Z][A-Z0-9_]+)=", example, re.M))
    # variables that are intentionally absent from .env.example (set only in a shell or optional)
    optional = {"GATEWAY_URL", "INTEGRATIONS_DATA_FILE", "RECON_DEFAULT_TOLERANCE_PCT", "WEAM_ENV_FILE", "LEAD_EVENTS_FLUSH_SECONDS", "LEAD_EVENTS_BATCH_SIZE", "LEAD_EVENTS_BUFFER_MAX",
                "LEAD_DEDUPE_MINUTES", "LEAD_EVENTS_RETENTION_DAYS", "LEAD_NOTIFY_WORKERS", "LEAD_NOTIFY_QUEUE_MAX", "LEAD_NOTIFY_TIMEOUT_SECONDS", "LEAD_RENOTIFY_SECONDS",
                "LEAD_RENOTIFY_MAX_ATTEMPTS", "LEAD_SPIKE_CHECK_SECONDS", "NOTIFY_HUBSPOT_BASE_URL"}
    missing = sorted(d for d in documented - in_example if d not in optional and not d.startswith("_"))
    assert not missing, f"documented but missing from .env.example: {missing}"


def test_logo_checklist_matches_catalogue_logo_fields():
    wanted = {m.group(1) for m in re.finditer(r"^([a-z0-9-]+)\.svg \|", read("logos/tools.txt"), re.M)}
    data = json.loads(read("services/integrations/data/integrations.json"))
    used = {i["logo"] for i in data["items"]}
    assert used <= wanted, f"catalogue logos not listed in logos/tools.txt: {sorted(used - wanted)}"
