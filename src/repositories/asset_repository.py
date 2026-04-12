# Project repository class for project related db operations

from pymongo import ASCENDING, DESCENDING
from repositories.base_repository import BaseRepository
from api_schemas.shared import PaginationRequest, SortRequest
from models.assets.asset import Asset
from logging import getLogger
from beanie import PydanticObjectId
from exceptions.asset_exception import AssetNotFoundException
from exceptions.db_exception import DBException
from enums.asset_enum import AssetMessages, AssetProcessingStatus
from exceptions.asset_exception import AssetDeletionException
import traceback

logger = getLogger("uvicorn.error.file_repository")

class AssetRepository(BaseRepository[Asset]):
    def __init__(self):
        super().__init__(Asset)

    # def _get_sort_fields(self) -> dict:
    #     return {}

    async def create(self, asset: Asset) -> Asset:
        return await asset.insert()

    async def get_by_id(self, asset_id: str) -> Asset:
        asset = await Asset.find_one(Asset.id == self._to_object_id(asset_id), with_children=True)
        if not asset:
            raise AssetNotFoundException(AssetMessages.ASSET_NOT_FOUND.value)
        return asset

    async def get_by_project_id(self, project_id: str) -> list[Asset]:
        assets = await Asset.find(Asset.project_id == self._to_object_id(project_id), with_children=True).to_list()
        return assets

    async def update_status(self, asset_id: str, status: AssetProcessingStatus) -> Asset:
        asset_obj_id = self._to_object_id(asset_id)
        await Asset.find_one(Asset.id == asset_obj_id, with_children=True).update({
            "$set": {
                "status": status
            }
        })

    async def delete(self, asset_id: str) -> bool:
        try:
            await Asset.find_one(Asset.id == self._to_object_id(asset_id), with_children=True).delete()
            return True
        except Exception as e:
            logger.error(f"Error deleting asset from db: {traceback.format_exc()}")
            raise AssetDeletionException(AssetMessages.ASSET_DELETION_FAILED.value)
        
    async def delete_by_project_id(self, project_id: str) -> None:
        try:
            await Asset.find(Asset.project_id == self._to_object_id(project_id), with_children=True).delete()
        except Exception as e:
            logger.error(f"Error deleting assets by project id: {traceback.format_exc()}")
            raise DBException(f"Error deleting assets by project id")

    async def update(self, asset_id: str, updates: dict) -> Asset:
        asset_obj_id = self._to_object_id(asset_id)
        asset = await self.get_by_id(asset_id)
        try:
            await Asset.find_one(Asset.id == asset_obj_id, with_children=True).update({
                "$set": updates
            })
            
        except Exception as e:
            logger.error(f"Error updating asset: {traceback.format_exc()}")
            raise DBException("Error updating asset")

    



