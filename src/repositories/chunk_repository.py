# Project repository class for project related db operations

from pymongo import ASCENDING, DESCENDING
from repositories.base_repository import BaseRepository
from api_schemas.shared import PaginationRequest, SortRequest
from models.chunk import Chunk
from logging import getLogger
from exceptions.asset_exception import AssetProcessingException
from enums.asset_enum import AssetMessages
from beanie import PydanticObjectId

logger = getLogger(__name__)

class ChunkRepository(BaseRepository[Chunk]):
    def __init__(self):
        super().__init__(Chunk)

    # def _get_sort_fields(self) -> dict:
    #     return {}

    # inster chunks in batch
    async def create_many(
        self, 
        chunks: list[Chunk],
    ) -> None:

        batch_size = self.settings.FILE_CHUNK_BATCH_SIZE

        #  TODO: enhance this logic
        #  Try to retry if the operation fails
        #  Try to track where the operation failed so next time we can start from there
        try:
            for i in range(0, len(chunks), batch_size):
                    batch = chunks[i:i + batch_size]
                    await Chunk.insert_many(batch)
        except Exception as e:
            logger.error(f"error creating chunks: {e}")
            # rollback and delete file chunks
            asset_id = chunks[0].asset_id
            await self.delete_by_asset_id(asset_id)
            raise AssetProcessingException(AssetMessages.ASSET_PROCESSING_FAILED.value)

    async def get_chunk_by_id(self, chunk_id: str) -> Chunk:
        return await Chunk.find_one(Chunk.chunk_id == chunk_id)

    async def delete_by_asset_id(self, asset_id: PydanticObjectId) -> None:
        await Chunk.find(Chunk.asset_id == asset_id).delete()

    async def get_count_by_asset_id(self, asset_id: str) -> int:
        return await Chunk.find(Chunk.asset_id == asset_id).count()

   