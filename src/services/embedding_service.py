from dependencies.llm import get_embedding_client
from store.llm.enum import InputType


class EmbeddingService:

    def __init__(self):
        self.client = get_embedding_client()
    
    def embed(self, texts: list[str], input_type: InputType = InputType.QUERY, metadata: list[dict] | None = None) -> list[list[float]] | None:
        return self.client.embed_texts(texts, metadata=metadata, input_type=input_type)