from functools import lru_cache 
from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings,SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_file_encoding="utf-8",extra="ignore")

    # 应用
    PORT: int = 3000
    APP_ENV: str = "development"
    ALLOWED_ORIGINS: str = '"http://localhost:5173"'

    #ai
    DEEPSEEK_API_KEY: str = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    PRIMARY_MODEL: str = "deepseek-chat"
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com/v1"

    # 本地 Ollama（第 05 册 embedding）
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_EMBED_MODEL: str = "bge-m3"

        # PostgreSQL
    DATABASE_URL: str = "postgresql+asyncpg://workmind:workmind@localhost:5432/workmind"

    # 精确缓存过期时间（毫秒）
    CACHE_TTL: int = 1_800_000

    @field_validator("DATABASE_URL")
    @classmethod
    def _normalize_database_url(cls, value: str) -> str:
        """把 `postgres://` / `postgresql://` 统一成 asyncpg 驱动写法。"""
        if value.startswith("postgres://"):
            return value.replace("postgres://", "postgresql+asyncpg://", 1)
        if value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgresql+asyncpg://", 1)
        return value

    @property
    def allowed_origins(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    @property
    def is_prod(self) -> bool:
        return self.APP_ENV == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()