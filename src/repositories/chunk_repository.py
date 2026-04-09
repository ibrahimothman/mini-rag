# Project repository class for project related db operations

from pymongo import ASCENDING, DESCENDING
from repositories.base_repository import BaseRepository
from api_schemas.shared import PaginationRequest, SortRequest
from models.chunk import Chunk
from logging import getLogger
from exceptions.db_exception import DBException
from beanie import PydanticObjectId
import traceback


class ChunkRepository(BaseRepository[Chunk]):
    def __init__(self):
        super().__init__(Chunk)
        self.logger = getLogger(__name__)

    # def _get_sort_fields(self) -> dict:
    #     return {}

    # inster chunks in batch
    async def create_many(
        self, 
        chunks: list[Chunk],
    ) -> list[PydanticObjectId]:

        if not chunks:
            self.logger.error("No chunks to create")
            raise DBException("No chunks to create")

        batch_size = self.settings.ASSET_CHUNK_BATCH_SIZE
        saved_chunks_ids: list[PydanticObjectId] = [] # list of inserted chunks ids to return
        

        #  TODO: enhance this logic
        #  Try to retry if the operation fails
        #  Try to track where the operation failed so next time we can start from there
        try:
            for i in range(0, len(chunks), batch_size):
                batch = chunks[i:i + batch_size]
                results = await Chunk.insert_many(batch)
                saved_chunks_ids.extend(results.inserted_ids)
                self.logger.error(f"saved_chunks_ids: {saved_chunks_ids}")
            return saved_chunks_ids
        except Exception as e:
            self.logger.error(f"error creating chunks: {traceback.format_exc()}")
            raise DBException(f"error creating chunks")

    async def get_by_id(self, id: str) -> Chunk:
        chunk = await Chunk.find_one(Chunk.chunk_id == self._to_object_id(id))
        if not chunk:
            raise DBException(f"chunk not found")
        return chunk
        

    async def get_by_asset_id(self, asset_id: str) -> list[Chunk]:
        chunks = await Chunk.find(Chunk.asset_id == self._to_object_id(asset_id)).to_list()
        if not chunks:
            raise DBException(f"chunks not found")
        return chunks
        

    async def get_by_project_id(self, project_id: str) -> list[Chunk]:
        return await Chunk.find(Chunk.project_id == self._to_object_id(project_id)).to_list()

    async def delete_by_id(self, id: str) -> None:
        await Chunk.find_one(Chunk.id == self._to_object_id(id)).delete()

    async def delete_by_asset_id(self, asset_id: str) -> None:
        try:
            await Chunk.find(Chunk.asset_id == self._to_object_id(asset_id)).delete()
        except Exception as e:
            self.logger.error(f"error deleting chunks by asset id: {traceback.format_exc()}")
            raise DBException(f"error deleting chunks by asset id")

    async def delete_by_project_id(self, project_id: str) -> None:
        await Chunk.find(Chunk.project_id == self._to_object_id(project_id)).delete()

    async def delete_all(self) -> None:
        await Chunk.delete_all()


   