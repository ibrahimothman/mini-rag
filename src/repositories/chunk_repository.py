# Project repository class for project related db operations

from pymongo import ASCENDING, DESCENDING
from repositories.base_repository import BaseRepository
from api_schemas.shared import PaginationRequest, SortRequest
from models.chunk import Chunk
from logging import getLogger
from exceptions.db_exception import DBException
from beanie import PydanticObjectId
import traceback
from beanie.operators import In


class ChunkRepository(BaseRepository[Chunk]):
    def __init__(self):
        super().__init__(Chunk)
        self.logger = getLogger(__name__)

    def _get_sort_fields(self) -> dict:
        return {
            "order": Chunk.order,
            "created_at": Chunk.created_at,
        }

    # inster chunks in batch
    async def create_many(
        self, 
        chunks: list[Chunk],
    ) -> list[PydanticObjectId]:

        if not chunks:
            self.logger.error("No chunks to create")
            raise DBException("No chunks to create")

        batch_size = self.settings.ASSET_CHUNK_BATCH_SIZE
        
        #  TODO: enhance this logic
        #  Try to retry if the operation fails
        #  Try to track where the operation failed so next time we can start from there
        try:
            for i in range(0, len(chunks), batch_size):
                batch = chunks[i:i + batch_size]
                await Chunk.insert_many(batch)
        except Exception as e:
            self.logger.error(f"error creating chunks: {traceback.format_exc()}")
            raise DBException(f"error creating chunks")

    async def get_by_id(self, id: str) -> Chunk:
        chunk = await Chunk.find_one(Chunk.chunk_id == self._to_object_id(id))
        if not chunk:
            raise DBException(f"chunk not found")
        return chunk
        

    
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


    async def get_by_filters(self, filters: dict) -> list[Chunk]:
        return await Chunk.find(filters).to_list()


    async def update_many(self, chunks: list[Chunk], update: dict) -> None:
        chunk_ids = [chunk.id for chunk in chunks]
        await Chunk.find(In(Chunk.id, chunk_ids)).update({"$set": update})

    async def count_by_asset_id(self, asset_id: str) -> int:
        return await Chunk.find(Chunk.asset_id == self._to_object_id(asset_id)).count()

    async def get_by_asset_id(
        self, 
        asset_id: str, 
        filters: dict | None = None, 
        pagination: PaginationRequest | None = None, 
        sort: SortRequest | None = None
    ) -> tuple[int, list[Chunk]]:

        # 1. build the query
        query = Chunk.find(Chunk.asset_id == self._to_object_id(asset_id))

        # 2. apply filters
        if filters:
            conditions = []
            for key, value in filters.items():
                field = getattr(Chunk, key)
                if field is None:
                    self.logger.warning(f"field {key} not found in Chunk model, skipping filter")
                    continue
                if isinstance(value, list):
                    conditions.append(In(field, value))
                else:
                    conditions.append(field == value)
            query = query.find(*conditions)
            self.logger.info(f"filtered query: {query}")

        # 3. count total
        total = await query.count()

        # 4. apply sorting
        if sort:
            sort_field = self._resolve_sort_field(sort.sort_by)
            sort_order = ASCENDING if sort.sort_order == "asc" else DESCENDING
            query = query.sort([(sort_field, sort_order)])

        # 5. apply pagination
        if pagination:
            skip = (pagination.page - 1) * pagination.limit
            query = query.skip(skip).limit(pagination.limit)
        chunks = await query.to_list()

        return total, chunks