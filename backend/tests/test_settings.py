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
        cookie_secure=True,
        cors_origins="https://app.example.com",
    )

    assert settings.environment == "production"


def test_production_environment_defaults_to_cross_site_cookie(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
    monkeypatch.setenv("SECRET_KEY", "production-secret-key-that-is-at-least-32-chars")
    monkeypatch.setenv("COOKIE_SECURE", "true")
    monkeypatch.setenv("CORS_ORIGINS", "https://app.example.com")
    monkeypatch.delenv("COOKIE_SAMESITE", raising=False)

    settings = Settings(_env_file=None)

    assert settings.cookie_samesite == "none"


def test_production_can_override_cookie_samesite():
    settings = Settings(
        _env_file=None,
        environment="production",
        database_url="postgresql://user:pass@localhost/db",
        secret_key="production-secret-key-that-is-at-least-32-chars",
        cookie_secure=True,
        cookie_samesite="lax",
        cors_origins="https://app.example.com",
    )

    assert settings.cookie_samesite == "lax"


def test_production_rejects_insecure_cookie():
    with pytest.raises(ValidationError, match="COOKIE_SECURE"):
        Settings(
            _env_file=None,
            environment="production",
            database_url="postgresql://user:pass@localhost/db",
            secret_key="production-secret-key-that-is-at-least-32-chars",
            cookie_secure=False,
            cors_origins="https://app.example.com",
        )


def test_cookie_samesite_none_requires_secure():
    with pytest.raises(ValidationError, match="COOKIE_SECURE"):
        Settings(
            _env_file=None,
            cookie_samesite="none",
            cookie_secure=False,
        )


def test_postgresql_url_selects_installed_psycopg_driver():
    assert (
        database_url_for_driver("postgresql://user:pass@localhost/db")
        == "postgresql+psycopg://user:pass@localhost/db"
    )
    assert (
        database_url_for_driver("postgresql+psycopg://user:pass@localhost/db")
        == "postgresql+psycopg://user:pass@localhost/db"
    )
