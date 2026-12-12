from typing import Any, Literal

from pydantic import Field, computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: Literal["development", "test", "production"] = "development"
    database_url: str = "sqlite:///./knowledge.db"
    secret_key: str = Field(
        default="development-only-change-this-secret-key-before-production",
        min_length=32,
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080
    gemini_api_keys: str = ""
    cors_origins: str = "http://localhost:5173"
    github_client_id: str = ""
    github_client_secret: str = ""
    cookie_name: str = "access_token"
    cookie_secure: bool = False
    cookie_domain: str | None = None
    cookie_httponly: bool = True
    cookie_samesite: str = "lax"

    @computed_field
    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]

    @model_validator(mode="before")
    @classmethod
    def default_production_cookie_samesite(cls, data: Any) -> Any:
        if (
            isinstance(data, dict)
            and data.get("environment") == "production"
            and "cookie_samesite" not in data
        ):
            return {**data, "cookie_samesite": "none"}
        return data

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        if self.environment == "production":
            if (
                self.secret_key
                == "development-only-change-this-secret-key-before-production"
            ):
                raise ValueError("SECRET_KEY must be configured in production")
            if not self.database_url.startswith(
                ("postgresql://", "postgresql+psycopg://")
            ):
                raise ValueError("DATABASE_URL must use PostgreSQL in production")
            if not self.cookie_secure:
                raise ValueError("COOKIE_SECURE must be true in production")
            if not self.cors_origins_list or any(
                origin.startswith("http://") for origin in self.cors_origins_list
            ):
                raise ValueError("CORS origins must use HTTPS in production")
        if self.cookie_samesite.lower() not in {"lax", "strict", "none"}:
            raise ValueError("COOKIE_SAMESITE must be lax, strict, or none")
        if self.cookie_samesite.lower() == "none" and not self.cookie_secure:
            raise ValueError("COOKIE_SAMESITE=none requires COOKIE_SECURE=true")
        return self


settings = Settings()
