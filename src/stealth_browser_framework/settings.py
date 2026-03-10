from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "stealth-browser-framework"
    app_host: str = "0.0.0.0"
    app_port: int = 8080
    log_level: str = "INFO"
    backend_type: str = "mock"
    profile_config_path: str = "/service/src/config/profiles.yml"
    pool_size: int = 3

    model_config = SettingsConfigDict(env_file=".env.example", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
