"""
Centralized, type-safe application configuration.
All environment variables are loaded and validated here — nowhere else
in the codebase should call os.getenv() directly. This keeps config
access consistent and makes missing/invalid env vars fail fast at
startup instead of at random runtime.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Supabase
    supabase_url: str
    supabase_service_key: str

    # Groq
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"

    # WhatsApp
    whatsapp_verify_token: str
    whatsapp_access_token: str
    whatsapp_phone_number_id: str

    # App
    app_env: str = "development"
    cors_origins: str = "http://localhost:3000"
    retrieval_top_k: int = 4

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — env is read once per process."""
    return Settings()
