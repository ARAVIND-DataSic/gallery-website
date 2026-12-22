from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Artwork Marketplace API"
    app_env: str = "development"
    debug: bool = False
    database_url: str = Field(default="sqlite:///./artworks.db")
    jwt_secret_key: str = "change-me-in-local-development"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    cors_origins: str = "http://127.0.0.1:8000,http://localhost:8000"
    default_currency: str = "USD"
    shipping_cents: int = 0
    tax_bps: int = 0
    quote_expire_minutes: int = 30
    payment_provider: str = "mock"
    payment_secret_key: str = ""
    payment_webhook_secret: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
