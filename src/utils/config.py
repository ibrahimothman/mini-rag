from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str
    APP_VERSION: str
    APP_DESCRIPTION: str
    UPLOADS_BASE_PATH: str

    ASSET_MIME_MAP: list[str]
    ASSET_MAX_SIZE: int
    ASSET_CHUNK_BATCH_SIZE: int
    ASSET_PROCESSING_BATCH_SIZE: int
    CHUNK_SIZE: int
    OVERLAP_SIZE: int

    
    MONGODB_URL: str
    MONGODB_NAME: str

    GENERATION_PROVIDER: str
    EMBEDDING_PROVIDER: str
    OPENAI_API_KEY: str | None = None
    OPENAI_API_URL: str | None = None
    VECTOR_DB_URL: str | None = None
    VECTOR_DB_COLLECTION: str | None = None
    VECTOR_DB_SIMILARITY: str | None = None
    VECTOR_DB_PROVIDER: str | None = None
    CLAUDE_API_KEY: str | None = None
    COHERE_API_KEY: str | None = None
    GROQ_API_KEY: str | None = None
    GEMINI_API_KEY: str | None = None
    GEMINI_EMBEDDING_BATCH_SIZE: int | None = None
    GENERATION_MODEL_ID: str | None = None
    EMBEDDING_MODEL_ID: str | None = None
    EMBEDDING_DIMENSIONS: int | None = None
    EMBEDDING_BATCH_SIZE: int | None = None
    DEFAULT_INPUT_MAX_CHARACTERS: int | None = None
    DEFAULT_OUTPUT_MAX_TOKENS: int | None = None
    DEFAULT_TEMPERATURE: float | None = None

    CHAT_HISTORY_LIMIT: int | None = None
    VECTOR_SEARCH_LIMIT: int | None = None
    CREATE_MESSAGE_BATCH_SIZE: int | None = None
    VECTOR_SEARCH_SCORE_THRESHOLD: float | None = None

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
