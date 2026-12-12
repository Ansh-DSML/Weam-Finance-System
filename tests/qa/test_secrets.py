"""
FILE: tests/qa/test_secrets.py
DOES: Acceptance tests for Task 0.3 (secrets and .env): generator, auditor and example-file hygiene.
HOLDS: gen_env/check_env behaviour including consistency rules, no secret ever printed, no real secret in .env.example.
"""
import re

import pytest
from qa_helpers import load_script, read


@pytest.fixture(scope="module")
def gen():
    return load_script("gen_env")


@pytest.fixture(scope="module")
def chk():
    return load_script("check_env")


@pytest.fixture()
def example():
    return read(".env.example")


def test_example_contains_only_placeholders_for_secrets(example, chk):
    env = chk.parse(example)
    for name, value in env.items():
        if re.search(r"(SECRET|PASSWORD|API_KEY|WEBHOOK)", name):
            assert value in {"", "change-me"}, f"{name} in .env.example looks like a real secret"


def test_generate_replaces_every_placeholder_with_strong_unique_secrets(gen, chk, example):
    text, names = gen.generate(example)
    env = chk.parse(text)
    assert not [k for k, v in env.items() if "change-me" in v], "a placeholder value survived"
    assert names, "nothing generated"
    values = [env[n] for n in names if n in {"HMAC_SECRET", "INTERNAL_API_KEY", "WP_DB_PASSWORD", "WP_DB_ROOT_PASSWORD",
                                             "POSTGRES_PASSWORD", "WP_ADMIN_PASSWORD"}]
    assert all(len(v) >= 32 for v in values)
    assert len(set(values)) == len(values), "independent secrets must not repeat"


def test_generate_keeps_linked_values_consistent(gen, chk, example):
    env = chk.parse(gen.generate(example)[0])
    assert env["HMAC_SECRET"] == env["WEAM_HMAC_SECRET"]
    assert env["LEAD_DATABASE_URL"].startswith("postgresql+psycopg://weam:" + env["POSTGRES_PASSWORD"] + "@postgres")


def test_generate_leaves_non_secret_lines_untouched(gen, chk, example):
    before, after = chk.parse(example), chk.parse(gen.generate(example)[0])
    for name in ("ENV", "LOG_LEVEL", "CALC_UNDERSTATEMENT_PCT", "CALC_AUTOMATION_SHARE", "NOTIFY_SMTP_HOST", "WP_SITE_URL"):
        assert before[name] == after[name]


def test_generated_env_passes_the_audit(gen, chk, example):
    text, _ = gen.generate(example)
    assert chk.problems(text, example) == []


def test_audit_flags_placeholder_short_and_dev_secrets(chk, example):
    assert any("change-me" in p for p in chk.problems(example, example))
    weak = example.replace("INTERNAL_API_KEY=change-me", "INTERNAL_API_KEY=short")
    assert any("INTERNAL_API_KEY" in p and "short" in p for p in chk.problems(weak, example))
    dev = example.replace("INTERNAL_API_KEY=change-me", "INTERNAL_API_KEY=dev-" + "x" * 40)
    assert any("INTERNAL_API_KEY" in p for p in chk.problems(dev, example))


def test_audit_flags_inconsistent_links_and_missing_variables(gen, chk, example):
    good, _ = gen.generate(example)
    env = chk.parse(good)
    bad = good.replace(f"WEAM_HMAC_SECRET={env['WEAM_HMAC_SECRET']}", "WEAM_HMAC_SECRET=" + "z" * 40)
    assert any("WEAM_HMAC_SECRET must equal" in p for p in chk.problems(bad, example))
    bad = good.replace(f":{env['POSTGRES_PASSWORD']}@", ":" + "q" * 40 + "@")
    assert any("LEAD_DATABASE_URL must equal" in p or "must equal POSTGRES_PASSWORD" in p for p in chk.problems(bad, example))
    missing = "\n".join(line for line in good.splitlines() if not line.startswith("CALC_AUTOMATION_SHARE"))
    assert any("CALC_AUTOMATION_SHARE" in p and "missing" in p for p in chk.problems(missing, example))


def test_production_mode_rejects_dev_only_settings(gen, chk, example):
    good, _ = gen.generate(example)
    probs = chk.problems(good, example, production=True)
    joined = " | ".join(probs)
    assert "ENV must be prod" in joined and "SMTP" in joined and "https" in joined
    prod = (good.replace("ENV=dev", "ENV=prod").replace("NOTIFY_SMTP_HOST=mailhog", "NOTIFY_SMTP_HOST=smtp.mail.example")
            .replace("NOTIFY_SMTP_USER=", "NOTIFY_SMTP_USER=apikey").replace("WP_SITE_URL=http://localhost:8080", "WP_SITE_URL=https://weam.ai"))
    assert chk.problems(prod, example, production=True) == []


def test_cli_never_prints_secret_values_and_will_not_overwrite(gen, tmp_path, capsys):
    out = tmp_path / ".env"
    example = tmp_path / ".env.example"
    example.write_text(read(".env.example"), encoding="utf-8")
    assert gen.main(["--example", str(example), "--output", str(out)]) == 0
    printed = capsys.readouterr().out
    secrets_in_file = [v for k, v in (line.split("=", 1) for line in out.read_text().splitlines() if "=" in line)
                       if len(v) >= 32]
    assert secrets_in_file and not any(s in printed for s in secrets_in_file)
    first = out.read_text()
    gen.main(["--example", str(example), "--output", str(out)])
    assert out.read_text() == first, "existing .env must not be overwritten without --force"
    assert "already exists" in capsys.readouterr().out
    gen.main(["--example", str(example), "--output", str(out), "--force"])
    assert out.read_text() != first


def test_audit_cli_exit_codes(gen, chk, tmp_path, capsys):
    example = tmp_path / ".env.example"
    example.write_text(read(".env.example"), encoding="utf-8")
    env = tmp_path / ".env"
    assert chk.main(["--env", str(env), "--example", str(example)]) == 1          # missing file
    gen.main(["--example", str(example), "--output", str(env)])
    assert chk.main(["--env", str(env), "--example", str(example)]) == 0
    assert "env OK" in capsys.readouterr().out
