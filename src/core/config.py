from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Movie Rating & Watchlist Monitoring System"
    app_version: str = "0.1.0"
    app_env: str = "development"

    database_url: str = (
        "postgresql+psycopg2://movie_admin:movie_secret_pass@localhost:5432/movie_monitoring"
    )
    test_database_url: str = (
        "postgresql+psycopg2://movie_test_admin:movie_test_pass@localhost:5433/movie_monitoring_test"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
