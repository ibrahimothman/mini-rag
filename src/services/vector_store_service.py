from dependencies.vector_db import get_vector_db_client
class VectorStoreService:
    def __init__(self):
        self.client = get_vector_db_client()

    def store(self, collection_name: str, vectors: list[list[float]], ids: list[str] | None = None, payloads: list[dict] | None = None) -> list:
        self.client.insert_many(
            collection_name=collection_name,
            vectors=vectors,
            ids=ids,
            payloads=payloads
        )

    def delete(self, collection_name: str, filters: dict | None = None) -> None:
        self.client.delete(collection_name, filters)


    def exists(self, collection_name: str) -> bool:
        return self.client.exists(collection_name)

    def create(self, collection_name: str, embedding_dimensions: int) -> str:
        self.client.create(collection_name, embedding_dimensions=embedding_dimensions)

    def search_by_vector(self, collection_name: str, vector: list[float], limit: int = 10) -> list[dict]:
        return self.client.search_by_vector(collection_name, vector, limit)

   