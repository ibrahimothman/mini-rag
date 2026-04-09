from services.chunking_service import ChunkingService
from services.embedding_service import EmbeddingService
from services.vector_store_service import VectorStoreService
from services.loading_service import LoadingService
from repositories.asset_repository import AssetRepository
from repositories.chunk_repository import ChunkRepository
from models.assets.asset import Asset
from store.llm.enum import InputType
from models.chunk import Chunk, ChunkMetadata
from beanie import PydanticObjectId
from enums.asset_enum import AssetStatus
from logging import getLogger
import traceback
import uuid
from utils import helpers
from datetime import datetime, timezone

class FileProcessingService:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store_service = VectorStoreService()
        self.asset_repository = AssetRepository()
        self.chunk_repository = ChunkRepository()

        self.logger = getLogger(__name__)

    async def process(
        self, 
        asset: Asset, 
        chunk_size: int, 
        overlap_size: int, 
        embedding_dimensions: int,
        project_vector_collection_name: str
    ) -> list:

        current_asset_status = asset.status
        chunks = []
        chunks_ids = None
        embeddings = None
        vectors_stored = False

        # uploaded, chunked, chunked_failed, embedded_failed, processed, processing_failed

        
        try:
            skip_chunking = current_asset_status == AssetStatus.EMBEDDING_FAILED
            if skip_chunking:
                chunks = await self.chunk_repository.get_by_asset_id(asset.id)
                chunks_ids = [chunk.id for chunk in chunks]
            else:   
                # 1. load the asset
                content = LoadingService.load(asset)

                # 2. chunk
                raw_chunks = ChunkingService.chunk(content, chunk_size, overlap_size)
                
                
                # 3. store chunks to MongoDB
                chunks = [
                    Chunk(
                        content=chunk.page_content,
                        metadata=ChunkMetadata(
                            page=chunk.metadata.get("page", 0),
                            total_pages=chunk.metadata.get("total_pages", 1),
                            title=f"{asset.name} | part {index + 1} | {chunk.page_content.split('.')[0].strip()}" # this can be helpful for better embeddings
                        ),
                        order=index,
                        asset_id=asset.id,
                        project_id=asset.project_id
                    ) for index, chunk in enumerate(raw_chunks)
                ]

                chunks_ids = await self.chunk_repository.create_many(chunks)

                # mark the asset as successfully chunked
                current_asset_status = AssetStatus.CHUNKED

            
                
            # 4. embed
            embeddings = self.embedding_service.embed(
                texts=[chunk.content for chunk in chunks],
                input_type=InputType.DOCUMENT,
                metadata=[chunk.metadata.model_dump() for chunk in chunks]
            )

            #5. store chunks to vector sotre
            # 5.1 get or create the collection
            if not self.vector_store_service.exists(project_vector_collection_name):
                self.vector_store_service.create(project_vector_collection_name, embedding_dimensions)

            self.vector_store_service.store(
                collection_name=project_vector_collection_name,
                vectors=embeddings,
                ids=[helpers.object_id_to_uuid(id) for id in chunks_ids],
                payloads=[{
                    "text": chunk.content,
                    "asset_id": str(chunk.asset_id),
                    "order": chunk.order,
                    **chunk.metadata.model_dump()
                } for chunk in chunks]
                
            )
            vectors_stored = True

            # mark the asset as successfully embedded
            current_asset_status = AssetStatus.PROCESSED

            
            try:    
                await self.asset_repository.update(asset.id, {
                    "status": current_asset_status,
                    "processed_at": datetime.now(timezone.utc)
                })
            except Exception as e:
                self.logger.error(f"could not update asset status in the db. Current asset status: {current_asset_status}. Error: {traceback.format_exc()}")

            return {
                "asset_id": str(asset.id),
                "status": AssetStatus.PROCESSED,
                "chunks_count": len(chunks),
            }
            

            
        except Exception as e:

            if not chunks_ids:
                current_asset_status = AssetStatus.CHUNKING_FAILED

            elif not embeddings:    
                current_asset_status = AssetStatus.EMBEDDING_FAILED

            elif not vectors_stored:
                self.vector_store_service.delete(
                    collection_name=project_vector_collection_name,
                    filters={
                        "asset_id": str(asset.id)
                    }
                )
                current_asset_status = AssetStatus.EMBEDDING_FAILED


            self.logger.error(f"Asset processing failed. Current asset status: {current_asset_status}. Error: {traceback.format_exc()}")

            try:
                await self.asset_repository.update(asset.id, {
                    "status": current_asset_status,
                    "processed_at": datetime.now(timezone.utc)
                })
            except Exception as e:
                self.logger.error(f"could not update asset status in the db after failed processing. Current asset status: {current_asset_status}. Error: {traceback.format_exc()}")
            

            return {
                "asset_id": str(asset.id),
                "status": AssetStatus.PROCESSING_FAILED,
                "chunks_count": len(chunks),
            }

       



  


      