from repositories.chunk_repository import ChunkRepository
from models.chunk import Chunk
from beanie import PydanticObjectId
from models.assets.asset import Asset
from enums.asset_enum import AssetProcessingStatus
from repositories.asset_repository import AssetRepository
from logging import getLogger


class DBStoreService:
    def __init__(self):
        self.chunk_repository = ChunkRepository()
        self.asset_repository = AssetRepository()
        self.logger = getLogger(__name__)

    async def store_chunks(self, asset: Asset, chunks: list) -> list:
        try:
            await self.chunk_repository.create_many(chunks)
            await self.asset_repository.update_status(asset.id, AssetProcessingStatus.PROCESSED)
            return {
                "asset_id": str(asset.id),
                "name": asset.name,
                "status": AssetProcessingStatus.PROCESSED,
                "chunks_count": len(chunks),
            }
        except Exception as e:
            self.logger.error(f"Error creating chunks: {e}")
            # delete all the asset's chunks
            await self.chunk_repository.delete_by_asset_id(asset.id)
            await self.asset_repository.update_status(asset.id, AssetProcessingStatus.PROCESSED)
            return {
                "asset_id": str(asset.id),
                "name": asset.name,
                "status": AssetProcessingStatus.PROCESSING_FAILED,
                "chunks_count": 0,
                "error": str(e),
            }
        