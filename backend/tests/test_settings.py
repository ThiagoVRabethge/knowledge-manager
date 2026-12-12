import pytest
from pydantic import ValidationError

from src.infra.database import database_url_for_driver
from src.infra.settings import Settings


def test_development_defaults_to_sqlite(monkeypatch):
    monkeypatch.delenv("ENVIRONMENT", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    settings = Settings(_env_file=None)

    assert settings.environment == "development"
    assert settings.database_url.startswith("sqlite:")


def test_legacy_gemini_environment_variables_are_not_used(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEYS", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "legacy-key")
    monkeypatch.setenv("GEMINI_MODEL", "legacy-model")
    settings = Settings(_env_file=None)

    assert settings.gemini_api_keys == ""
    assert not hasattr(settings, "gemini_api_key")
    assert not hasattr(settings, "gemini_model")


def test_production_rejects_sqlite():
    with pytest.raises(ValidationError, match="must use PostgreSQL"):
        Settings(
            _env_file=None,
            environment="production",
            database_url="sqlite:///./knowledge.db",
            secret_key="production-secret-key-that-is-at-least-32-chars",
        )


def test_production_rejects_development_secret():
    with pytest.raises(ValidationError, match="must be configured"):
        Settings(
            _env_file=None,
            environment="production",
            database_url="postgresql://user:pass@localhost/db",
        )


def test_production_accepts_postgresql_with_configured_secret():
    settings = Settings(
        _env_file=None,
        environment="production",
        database_url="postgresql://user:pass@localhost/db",
        secret_key="production-secret-key-that-is-at-least-32-chars",
        cors_origins="https://app.example.com",
    )

    assert settings.environment == "production"


def test_production_settings_do_not_require_cookie_configuration(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
    monkeypatch.setenv("SECRET_KEY", "production-secret-key-that-is-at-least-32-chars")
    monkeypatch.setenv("CORS_ORIGINS", "https://app.example.com")
    for key in (
        "COOKIE_NAME",
        "COOKIE_SECURE",
        "COOKIE_DOMAIN",
        "COOKIE_HTTPONLY",
        "COOKIE_SAMESITE",
    ):
        monkeypatch.delenv(key, raising=False)

    settings = Settings(_env_file=None)

    assert settings.environment == "production"


def test_postgresql_url_selects_installed_psycopg_driver():
    assert (
        database_url_for_driver("postgresql://user:pass@localhost/db")
        == "postgresql+psycopg://user:pass@localhost/db"
    )
    assert (
        database_url_for_driver("postgresql+psycopg://user:pass@localhost/db")
        == "postgresql+psycopg://user:pass@localhost/db"
    )
