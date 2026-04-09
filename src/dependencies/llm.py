from functools import lru_cache
from store.llm.llm_factory import LLMFactory
from store.llm.llm_strategy import ILLMStrategy
from utils.config import get_settings


@lru_cache
def get_generation_client() -> ILLMStrategy:
    settings = get_settings()
    llm_factory = LLMFactory(settings)
    client = llm_factory.create(settings.GENERATION_PROVIDER)
    client.set_generation_model_id(settings.GENERATION_MODEL_ID)
    return client   


@lru_cache
def get_embedding_client() -> ILLMStrategy:
    settings = get_settings()
    llm_factory = LLMFactory(settings)
    client = llm_factory.create(settings.EMBEDDING_PROVIDER)
    client.set_embedding_model_id(settings.EMBEDDING_MODEL_ID, settings.EMBEDDING_DIMENSIONS)
    return client
