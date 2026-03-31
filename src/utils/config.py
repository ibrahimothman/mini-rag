from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str
    APP_VERSION: str
    APP_DESCRIPTION: str
    OPENAI_API_KEY: str
    FILE_ALLOWED_EXTENSIONS: list[str]
    FILE_MAX_SIZE: int
    FILE_CHUNK_SIZE: int
   
    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
