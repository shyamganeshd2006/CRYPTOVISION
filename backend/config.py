from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).parent / ".env")

    coingecko_api_key: SecretStr = SecretStr("")
    database_url: SecretStr = SecretStr("")
    frontend_origin: str = "http://localhost:5173"
    refresh_interval_seconds: int = 300


settings = Settings()