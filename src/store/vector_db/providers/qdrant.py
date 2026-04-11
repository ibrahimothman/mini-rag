from ..vectory_db_strategy import IVectorDBStrategy
from qdrant_client import QdrantClient, models
from store.vector_db.enum import VectorDBSimilarity
from store.vector_db.vector_db_exception import VectorDBException, VectorDBCollectionNotFoundException
import logging
from typing import List
from exceptions.shared import NotFoundException
class QdrantProvider(IVectorDBStrategy):
    similarity_map = {
        VectorDBSimilarity.COSINE: models.Distance.COSINE,
        VectorDBSimilarity.DOT: models.Distance.DOT,
    }
    def __init__(self, url: str, similarity: VectorDBSimilarity):
        self.url = url
        self.similarity = self.similarity_map[similarity]
        self.client = QdrantClient(
            url=self.url,
        )
        
        self.logger = logging.getLogger(__name__)


    def exists(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name)
        

    def create(self, collection_name: str, embedding_dimensions: int) -> None:
        if not self.exists(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(size=embedding_dimensions, distance=self.similarity),
            )
        

    def info(self, collection_name: str) -> dict:
        if not self.exists(collection_name):
            self.logger.error(f"Collection {collection_name} does not exist")
            raise VectorDBCollectionNotFoundException(f"Collection \"{collection_name}\" does not exist")

        return self.client.get_collection(collection_name=collection_name)

    def list(self) -> List[str]:
        return self.client.get_collections()


    def insert_many(
        self, 
        collection_name: str, 
        vectors: List[List[float]], 
        ids: List[str] | None = None,
        payloads: List[dict] | None = None, 
        batch_size: int | None = 50
    ) -> None:

        if not self.exists(collection_name):
            self.logger.error(f"Collection {collection_name} does not exist")
            raise VectorDBCollectionNotFoundException(f"Collection \"{collection_name}\" does not exist")
    
        if payloads is None:
            payloads = [{}] * len(vectors)

        if ids is None:
            ids = [None] * len(vectors)

       # insert in batches
        points = [
            models.PointStruct(
                id=ids[i],
                payload={
                **payloads[i]
            },
            vector=vectors[i],
        ) for i in range(len(vectors))]

        try:
            # upload_points supports batching by default
            self.client.upload_points(
                collection_name=collection_name,
                points=points,
                # parallel=2,
                # max_retries=3,
            )
        except Exception as e:
            self.logger.error(f"Error inserting points into collection {collection_name}: {e}")
            raise VectorDBException(f"Error inserting points into collection {collection_name}: {e}")

    def delete(self, collection_name: str, filters: dict | None = None) -> None:
        if not self.exists(collection_name):
            self.logger.error(f"Collection {collection_name} does not exist")
            raise NotFoundException(f"Collection \"{collection_name}\" does not exist")

        if filters:
            clean_fields = {k: v for k, v in filters.items() if v is not None}
            conditions = [
                models.FieldCondition(
                    key=k,
                    match=models.MatchValue(value=v),
                )
                for k, v in clean_fields.items()
            ]

            self.client.delete(
                collection_name=collection_name,
                points_selector=models.FilterSelector(
                    filter=models.Filter(
                        must=conditions,
                    )
                ),
            )
        else:
            self.client.delete_collection(collection_name=collection_name)

        
    def search_by_vector(self, collection_name: str, vector: List[float], limit: int | None = 10,filter: dict | None = None) -> List[dict]:
        if not self.exists(collection_name):
            self.logger.error(f"Collection {collection_name} does not exist")
            raise VectorDBCollectionNotFoundException(f"Collection {collection_name} does not exist")

        response = self.client.query_points(
            collection_name=collection_name,
            query=vector, # also you can pass the point id
            # query_filter=,
            # search_params=models.SearchParams(hnsw_ef=128, exact=False),
            limit=limit,
        )

        # response example
        # {
        #   "result": [
        #     { "id": 10, "score": 0.81 },
        #     { "id": 14, "score": 0.75 },
        #     { "id": 11, "score": 0.73 }
        #   ],
        #   "status": "ok",
        #   "time": 0.001
        # }

        return response.points