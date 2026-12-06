from typing import Literal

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
    gemini_api_key: str = ""
    gemini_api_keys: str = ""
    gemini_model: str = "gemini-1.5-flash-latest"
    gemini_fallback_models: str = ""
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
        return self


settings = Settings()
