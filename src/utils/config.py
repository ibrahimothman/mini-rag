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

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
