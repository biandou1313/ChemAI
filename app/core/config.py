"""Application settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ChemAI"
    database_url: str = "sqlite:///./data/chemai.db"

    jwt_secret: str = "dev-only-change-me"
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "chemai"
    jwt_audience: str = "chemai-api"
    access_token_minutes: int = 15
    refresh_token_days: int = 7

    # Chroma / question vector retrieval (Doc 24 §8)
    chroma_db_path: str = "data/chroma"
    chroma_collection: str = "exam_questions"
    chroma_embed_model: str = "text-embedding-v3"
    chroma_embed_dim: int = 1024
    vector_test_mode: bool = False
    dashscope_api_key: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
