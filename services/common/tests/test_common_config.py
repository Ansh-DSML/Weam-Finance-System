"""
FILE: services/common/tests/test_common_config.py
DOES: Tests the shared settings: fail-fast on weak secrets in protected environments and .env discovery.
HOLDS: prod/staging refusal without leaking values, dev leniency, env-file override, file loading.
"""
from pathlib import Path

import pytest
from weam_common import config
from weam_common.config import CommonSettings, weak_secret_names

STRONG = "s" * 40


def test_dev_allows_default_secrets():
    s = CommonSettings(env="dev")
    assert s.hmac_secret == "dev-hmac-secret"


@pytest.mark.parametrize("env", ["prod", "production", "staging", "PROD", " Production "])
def test_protected_envs_refuse_default_secrets(env):
    with pytest.raises(RuntimeError) as e:
        CommonSettings(env=env)
    assert "HMAC_SECRET" in str(e.value) and "INTERNAL_API_KEY" in str(e.value)


def test_refusal_never_echoes_secret_values():
    with pytest.raises(RuntimeError) as e:
        CommonSettings(env="prod", hmac_secret="change-me", internal_api_key="hunter2hunter2")
    assert "hunter2" not in str(e.value) and "change-me" not in str(e.value)


def test_short_secret_is_refused_in_prod():
    with pytest.raises(RuntimeError, match="INTERNAL_API_KEY"):
        CommonSettings(env="prod", hmac_secret=STRONG, internal_api_key="too-short")


def test_strong_secrets_start_in_prod():
    s = CommonSettings(env="prod", hmac_secret=STRONG, internal_api_key=STRONG + "x")
    assert s.env == "prod"


def test_weak_secret_names_helper():
    assert weak_secret_names(A="change-me", B=STRONG, C="", D="dev-internal-key") == ["A", "C", "D"]


def test_env_file_override(monkeypatch):
    monkeypatch.setenv("WEAM_ENV_FILE", "")
    assert config._env_files() is None
    monkeypatch.setenv("WEAM_ENV_FILE", "custom.env")
    assert config._env_files() == ("custom.env",)
    monkeypatch.delenv("WEAM_ENV_FILE")
    files = config._env_files()
    assert files is not None and files[0] == ".env" and Path(files[1]).name == ".env"


def test_root_env_points_at_repo_root_regardless_of_cwd():
    assert (config.ROOT_ENV.parent / "pyproject.toml").exists()


def test_settings_load_values_from_an_env_file(tmp_path):
    f = tmp_path / "x.env"
    f.write_text(f"ENV=staging\nHMAC_SECRET={STRONG}\nINTERNAL_API_KEY={STRONG}1\nLOG_LEVEL=DEBUG\n", encoding="utf-8")
    s = CommonSettings(_env_file=str(f))
    assert (s.env, s.log_level, s.hmac_secret) == ("staging", "DEBUG", STRONG)
