from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Process Assist"
    app_env: str = "development"
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    secret_key: str = "change-this-secret-key-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    mongodb_uri: str = "mongodb://127.0.0.1:27017"
    mongodb_db: str = "process_assist"
    cors_origins: str = "http://127.0.0.1:5500,http://localhost:5500"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
