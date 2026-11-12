from pathlib import Path

import pytest

from app.config import Settings


def test_environment_configuration(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("LOG_LEVEL", "warning")
    monkeypatch.setenv("STATIC_DIR", str(tmp_path))
    settings = Settings.from_env()
    assert settings.app_env == "production"
    assert settings.log_level == "warning"
    assert settings.frontend_directory() == tmp_path


@pytest.mark.parametrize("kwargs", [{"app_env": "staging"}, {"log_level": "bogus"}])
def test_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        Settings(**kwargs)


def test_default_production_asset_contract():
    path = Settings(app_env="production").frontend_directory()
    assert path == Path(__file__).resolve().parents[1] / "app" / "static"
