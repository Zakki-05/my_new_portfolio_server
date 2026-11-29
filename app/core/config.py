"""Application configuration via environment variables."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_name: str = "Zakki Portfolio API"
    app_env: str = "development"
    debug: bool = False

    # Database (optional — portfolio content served from files)
    database_url: str = ""
    db_pool_size: int = 5
    db_max_overflow: int = 10

    # CORS
    allowed_origins: str = "http://localhost:3000,http://localhost:5173"

    # GitHub integration
    github_username: str = "Zakki-05"
    github_token: str = ""
    github_cache_ttl_seconds: int = 3600  # 1 hour

    # LLM provider (configurable)
    llm_provider: str = ""          # "openai" | "google" | "groq" | ""
    llm_api_key: str = ""
    llm_model: str = ""

    # Email (SMTP)
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_use_tls: bool = True
    contact_recipient_email: str = "zakkiadnan05@gmail.com"

    # Analytics
    enable_analytics: bool = False

    # Security
    max_contact_message_length: int = 5000
    max_chat_message_length: int = 500
    rate_limit_per_minute: int = 60
    chat_rate_limit_per_minute: int = 15
    contact_rate_limit_per_minute: int = 5


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
