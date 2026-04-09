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
        