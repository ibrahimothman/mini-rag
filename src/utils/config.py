from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str
    APP_VERSION: str
    APP_DESCRIPTION: str
    UPLOADS_BASE_PATH: str

    FILE_ALLOWED_EXTENSIONS: set[str]
    FILE_MAX_SIZE: int
    FILE_CHUNK_SIZE: int
    FILE_CHUNK_BATCH_SIZE: int
    
    MONGODB_URL: str
    MONGODB_NAME: str

    GENERATION_PROVIDER: str
    EMBEDDING_PROVIDER: str
    OPENAI_API_KEY: str | None = None
    OPENAI_API_URL: str | None = None
    COHERE_API_KEY: str | None = None
    GENERATION_MODEL_ID: str | None = None
    EMBEDDING_MODEL_ID: str | None = None
    EMBEDDING_DIMENSIONS: int | None = None
    DEFAULT_INPUT_MAX_TOKENS: int | None = None
    DEFAULT_OUTPUT_MAX_TOKENS: int | None = None
    DEFAULT_TEMPERATURE: float | None = None

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
