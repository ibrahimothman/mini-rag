from store.vector_db.enum import VectorDBProvider
from store.vector_db.providers.qdrant import QdrantProvider
from store.vector_db.vectory_db_strategy import IVectorDBStrategy
from exceptions.shared import NotFoundException
from store.vector_db.enum import VectorDBSimilarity

class VectorDBFactory:
    _providers = {
        VectorDBProvider.QDRANT: QdrantProvider,
    }

    def __init__(self, url: str, similarity: VectorDBSimilarity):
        self.url = url
        self.similarity = similarity


    def create(self, provider: str) -> IVectorDBStrategy:
        provider = self._providers[provider]
        if not provider:
            raise NotFoundException(f"Unsupported vector db provider: {provider}")
        return provider(url=self.url, similarity=self.similarity)