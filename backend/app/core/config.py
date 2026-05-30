from functools import lru_cache
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    # Application
    app_name: str = "PMP Horizon"
    app_version: str = "1.0.0"
    debug: bool = False
    secret_key: str = "changeme-in-production"
    access_token_expire_minutes: int = 480

    # Database
    database_url: str = "postgresql+asyncpg://pmp_user:pmp_password@localhost:5432/pmp_horizon"
    database_pool_size: int = 10
    database_max_overflow: int = 20

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # CORS — mendukung format CSV dan JSON array
    # CSV  : ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
    # JSON : ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:3001"]
    allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Pagination
    default_page_size: int = 20
    max_page_size: int = 100

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_origins(cls, v: str | list) -> list[str]:
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("["):
                import json
                return json.loads(v)
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
