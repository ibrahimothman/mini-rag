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
from enums.asset_enum import AssetProcessingStatus
from logging import getLogger
import traceback
from utils import helpers
from datetime import datetime, timezone
from utils.config import Settings
from enums.asset_enum import ChunkStatus
from api_schemas.shared import PaginationRequest

class FileProcessingService:
    def __init__(self, settings: Settings):
        self.embedding_service = EmbeddingService()
        self.vector_store_service = VectorStoreService()
        self.asset_repository = AssetRepository()
        self.chunk_repository = ChunkRepository()
        self.settings = settings
        self.logger = getLogger(__name__)

    async def process(
        self, 
        asset: Asset, 
        chunk_size: int, 
        overlap_size: int, 
        project_vector_collection_name: str
    ) -> list:
        
        processing_batch_size = self.settings.ASSET_PROCESSING_BATCH_SIZE
        chunks_count = 0

        try:
            
            existing_chunks_count = await self.chunk_repository.count_by_asset_id(asset.id)
            # never processed -> chunk and save
            if existing_chunks_count == 0:
                self.logger.info(f"Chunking asset {asset.id}")
                raw_chunks = self._chunk_asset(asset, chunk_size, overlap_size)
                await self.chunk_repository.create_many(raw_chunks)
                chunks_count = len(raw_chunks)

            else:
                self.logger.info(f"Asset {asset.id} already has {existing_chunks_count} chunks")
                chunks_count = existing_chunks_count
            
            # start processing the unprocessed chunks in batches
            count = 0
            while True:
                self.logger.info(f"Getting unprocessed chunks for asset {asset.id}")
                total, unprocessed_chunks = await self.chunk_repository.get_by_asset_id(
                    asset_id=asset.id,
                    filters={"asset_id": asset.id, "status": [ChunkStatus.CREATED, ChunkStatus.FAILED]},
                    pagination=PaginationRequest(page=1, limit=processing_batch_size)
                )

                if not unprocessed_chunks: # no more unprocessed chunks
                    break

                # embed and store the embeddings
                embeddings = self._embed_chunks(unprocessed_chunks)
                self._store_embeddings(embeddings, unprocessed_chunks, project_vector_collection_name)

                # update the chunks status to processed
                await self.chunk_repository.update_many(unprocessed_chunks, {
                    "status": ChunkStatus.PROCESSED
                })

                count += len(unprocessed_chunks)
                self.logger.info(f"Processed {chunks_count}/{total} chunks for asset {asset.id}")

        
            # finally, update the asset status
            await self.asset_repository.update(asset.id, {
                "processing_status": AssetProcessingStatus.PROCESSED,
                "last_processing_at": datetime.now(timezone.utc)

            })

            return {
                "asset_id": str(asset.id),
                "processing_status": AssetProcessingStatus.PROCESSED,
                "chunks_count": chunks_count,
            }
            

            
        except Exception as e:
            self.logger.error(f"Asset processing failed. Error: {traceback.format_exc()}")
            await self.asset_repository.update(asset.id, {
                "processing_status": AssetProcessingStatus.FAILED,
                "last_processing_at": datetime.now(timezone.utc)
            })
            
            return {
                "asset_id": str(asset.id),
                "processing_status": AssetProcessingStatus.FAILED,
                "chunks_count": chunks_count,
            }

    def _chunk_asset(self, asset: Asset, chunk_size: int, overlap_size: int) -> list[Chunk]:
        # 1. load the asset
        content = LoadingService.load(asset)

        # 2. chunk
        raw_chunks = ChunkingService.chunk(content, chunk_size, overlap_size)

        # 3. create chunks
        return [
            Chunk(
                content=chunk.page_content,
                metadata=ChunkMetadata(
                    page=chunk.metadata.get("page", 0),
                    total_pages=chunk.metadata.get("total_pages", 1),
                    source=asset.name,
                    title=f"{asset.name} | part {index + 1} | {chunk.page_content.split('.')[0].strip()}" # this can be helpful for better embeddings
                ),
                order=index,
                asset_id=asset.id,
                project_id=asset.project_id
            ) for index, chunk in enumerate(raw_chunks)
        ]

    def _embed_chunks(self, chunks: list[Chunk]) -> list[list[float]]:
        embeddings = self.embedding_service.embed(
            texts=[chunk.content for chunk in chunks],
            input_type=InputType.DOCUMENT,
            metadata=[chunk.metadata.model_dump() for chunk in chunks])
        return embeddings

    def _store_embeddings(self, embeddings: list[list[float]], chunks: list[Chunk], project_vector_collection_name: str) -> None:
        ids = []
        payloads = []
        for chunk in chunks:
            ids.append(helpers.object_id_to_uuid(chunk.id))
            payloads.append({
                "text": chunk.content,
                "asset_id": str(chunk.asset_id),
                **chunk.metadata.model_dump()
            })

        self.vector_store_service.store(
            collection_name=project_vector_collection_name,
            vectors=embeddings,
            ids=ids,
            payloads=payloads
        )
       



  


      