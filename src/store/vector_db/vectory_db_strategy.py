from abc import ABC, abstractmethod
from typing import List
class IVectorDBStrategy(ABC):

    # connect, disconnect, exists, create, delete, get, update, list

    # @abstractmethod
    # def connect(self):
    #     pass

    # @abstractmethod
    # def disconnect(self):
    #     pass

    @abstractmethod
    def exists(self, collection_name: str) -> bool:
        pass

    @abstractmethod
    def create(self, collection_name: str, embedding_dimensions: int) -> None:
        pass

    @abstractmethod
    def delete(self, collection_name: str, filters: dict | None = None) -> None:
        pass

    @abstractmethod
    def list(self):
        pass

    @abstractmethod
    def info(self, collection_name: str) -> dict:
        pass


    @abstractmethod
    def insert_many(
        self, 
        collection_name: str, 
        vectors: List[List[float]], 
        ids: List[str] | None = None,
        payloads: List[dict] | None = None,
        batch_size: int | None = 50) -> None:
        pass

    @abstractmethod
    def search_by_vector(
        self, 
        collection_name: str, 
        vector: List[float], 
        limit: int | None = 10) -> List[dict]:
        pass

   
