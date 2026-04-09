from store.llm.llm_factory import LLMFactory
from utils.config import get_settings
from dependencies.llm import get_embedding_client
from store.llm.enum import InputType


class EmbeddingService:

    def embed(self, texts: list[str], input_type: InputType | None = None, metadata: list[dict] | None = None) -> list[list[float]] | None:
        client = get_embedding_client()
        return client.embed_texts(texts, metadata=metadata, input_type=input_type)