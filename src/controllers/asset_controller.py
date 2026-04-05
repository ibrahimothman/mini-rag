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


logger = getLogger("uvicorn.error.project_controller")

class AssetController(BaseController):
    def __init__(self):
        super().__init__()
        self.asset_repository = AssetRepository()


    async def get_by_project_id(self, project_id: str) -> list[Asset]:
        return await self.asset_repository.get_by_project_id(PydanticObjectId(project_id))

   
       