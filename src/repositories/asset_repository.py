# Project repository class for project related db operations

from pymongo import ASCENDING, DESCENDING
from repositories.base_repository import BaseRepository
from api_schemas.shared import PaginationRequest, SortRequest
from models.assets.asset import Asset
from logging import getLogger
from beanie import PydanticObjectId
from exceptions.asset_exception import AssetNotFoundException
from enums.asset_enum import AssetMessages, AssetStatus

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

    async def update_status(self, asset_id: str, status: AssetStatus) -> Asset:
        asset_obj_id = self._to_object_id(asset_id)
        await Asset.find_one(Asset.id == asset_obj_id, with_children=True).update({
            "$set": {
                "status": status
            }
        })

    


    



