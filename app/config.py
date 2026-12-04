from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: SecretStr | None = None
    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-3.5-flash-lite"
    allowed_schemas: str = "public"
    max_result_rows: int = Field(default=100, ge=1, le=500)
    statement_timeout_ms: int = Field(default=5000, ge=100, le=60000)

    @property
    def schema_names(self) -> list[str]:
        return [name.strip() for name in self.allowed_schemas.split(",") if name.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
