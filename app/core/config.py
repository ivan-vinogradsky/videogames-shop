import json
from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "GameVault API"
    environment: str = "development"
    api_prefix: str = "/api"

    database_url: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/videogames_shop"
    )

    jwt_secret_key: str = "change-this-secret-in-production"
    sqladmin_secret_key: str = "change-this-sqladmin-secret-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    auth_access_cookie_name: str = "gamevault_access_token"
    auth_refresh_cookie_name: str = "gamevault_refresh_token"
    auth_cookie_secure: bool = False
    auth_cookie_samesite: str = "lax"
    media_dir: str = "media"
    media_url_prefix: str = "/media"
    max_upload_size_mb: int = 8

    cors_origins: str = (
        "http://localhost:5173,"
        "http://127.0.0.1:5173,"
        "http://localhost:8080,"
        "http://127.0.0.1:8080"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        value = self.cors_origins.strip()
        if value.startswith("["):
            return list(json.loads(value))
        return [origin.strip() for origin in value.split(",") if origin.strip()]

    @model_validator(mode="after")
    def validate_security_settings(self) -> "Settings":
        samesite = self.auth_cookie_samesite.lower()
        if samesite not in {"lax", "strict", "none"}:
            raise ValueError("AUTH_COOKIE_SAMESITE must be one of: lax, strict, none")
        if samesite == "none" and not self.auth_cookie_secure:
            raise ValueError("AUTH_COOKIE_SECURE must be true when SameSite=None")

        if self.environment.lower() in {"production", "prod"}:
            if self.jwt_secret_key.startswith("change-this"):
                raise ValueError("JWT_SECRET_KEY must be configured in production")
            if self.sqladmin_secret_key.startswith("change-this"):
                raise ValueError("SQLADMIN_SECRET_KEY must be configured in production")
            if not self.auth_cookie_secure:
                raise ValueError("AUTH_COOKIE_SECURE must be true in production")

        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
