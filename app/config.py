"""Application configuration from environment."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/client_data_db"
    database_sync_url: str = "postgresql://user:password@localhost:5432/client_data_db"
    database_url_test: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/client_data_test"
    secret_key: str = "change-me-in-production"
    api_key_read: str = ""
    api_key_write: str = ""
    env: str = "development"
    log_level: str = "INFO"


settings = Settings()
