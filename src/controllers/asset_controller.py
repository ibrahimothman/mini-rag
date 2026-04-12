from .base_controller import BaseController
import os
from models.project import Project
from repositories import ProjectRepository, ChunkRepository,AssetRepository
from logging import getLogger
from exceptions.project import ProjectCreationException, ProjectNotFoundException
from enums.project import ProjectMessages
from api_schemas.shared import PaginationRequest, SortRequest
from api_schemas.project import ProjectFilterRequest
from beanie import PydanticObjectId
from models.assets.asset import Asset
from enums.asset_enum import AssetMessages
from services.storage_service import StorageService
from exceptions.asset_exception import AssetNotFoundException, AssetDeletionException
from pathlib import Path
import traceback
from services import VectorStoreService

logger = getLogger("uvicorn.error.project_controller")

class AssetController(BaseController):
    def __init__(self):
        super().__init__()
        self.asset_repository = AssetRepository()
        self.storage_service = StorageService(self.settings)
        self.project_repository = ProjectRepository()
        self.chunk_repository = ChunkRepository()


    async def handle_delete(self, asset_id: str) -> bool:
 
        
        asset = await self.asset_repository.get_by_id(asset_id)
        project = await self.project_repository.get_by_id(asset.project_id)
        collection_name = project.vector_collection_name
        
        self.storage_service.delete(Path(asset.path))
        # TODO: what if the db deletion fails? how to handle it?

        # delete the assets related vectors from the vector db
        VectorStoreService().delete(collection_name, filters={"asset_id": asset_id})

        # delete the asset's chunks
        await self.chunk_repository.delete_by_asset_id(asset_id)
        await self.asset_repository.delete(asset_id)
        return True
    

   
       