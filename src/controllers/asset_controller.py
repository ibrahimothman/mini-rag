from .base_controller import BaseController
import os
from models.project import Project
from repositories.project_repository import ProjectRepository
from logging import getLogger
from exceptions.project import ProjectCreationException, ProjectNotFoundException
from enums.project import ProjectMessages
from api_schemas.shared import PaginationRequest, SortRequest
from api_schemas.project import ProjectFilterRequest
from beanie import PydanticObjectId
from repositories.asset_repository import AssetRepository
from models.assets.asset import Asset
from enums.asset_enum import AssetMessages
from services.storage_service import StorageService
from exceptions.asset_exception import AssetNotFoundException, AssetDeletionException
from pathlib import Path
import traceback

logger = getLogger("uvicorn.error.project_controller")

class AssetController(BaseController):
    def __init__(self):
        super().__init__()
        self.asset_repository = AssetRepository()
        self.storage_service = StorageService(self.settings)


    async def handle_delete(self, asset_id: str) -> bool:
 
        asset = await self.asset_repository.get_by_id(asset_id)
        if not asset:
            raise AssetNotFoundException(AssetMessages.ASSET_NOT_FOUND.value)
        self.storage_service.delete(Path(asset.path))
        # TODO: what if the db deletion fails? how to handle it?
        await self.asset_repository.delete(asset_id)
        return True
    

   
       