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
from controllers.asset_controller import AssetController
from repositories.asset_repository import AssetRepository
from repositories.chunk_repository import ChunkRepository
from services.vector_store_service import VectorStoreService
from exceptions.project import ProjectDeletionException
import traceback
from services.storage_service import StorageService
from pathlib import Path


class ProjectController(BaseController):
    def __init__(self):
        super().__init__()
        self.project_repository = ProjectRepository()
        self.asset_repository = AssetRepository()
        self.chunk_repository = ChunkRepository()
        self.vector_store_service = VectorStoreService()
        self.storage_service = StorageService(self.settings)
        self.vector_store_service = VectorStoreService()

        self.logger = getLogger(__name__)

    async def create_project(self) -> Project:
        project = await self.project_repository.create(Project())
        self.vector_store_service.create(project.vector_collection_name, self.settings.EMBEDDING_DIMENSIONS)
        return project

    def get_project_path(self, project_id: str) -> str:
        project_path = os.path.join(self.uploads_base_path, project_id)
        if not os.path.exists(project_path):
            os.makedirs(project_path, exist_ok=True)
        return project_path


    # this method will return a project by id or create a new project if project_id is not provided
    async def get_by_id(self, project_id: str) -> Project:
        return await self.project_repository.get_by_id(project_id)

    async def get_by_id_with_assets(self, project_id: str) -> Project:
        project = await self.get_by_id(project_id)
        assets = await self.asset_repository.get_by_project_id(project_id)
        return project, assets

    async def get_projects(
        self, 
        pagination: PaginationRequest,
        sort: SortRequest,
        filters: ProjectFilterRequest | None = None
    ) -> list[Project]:

        total, projects = await self.project_repository.get_all(pagination, sort, filters)
  
        pages = total // pagination.limit + (1 if total % pagination.limit > 0 else 0)
        has_next = pagination.page < pages
        has_previous = pagination.page > 1

        return total, projects, pages, has_next, has_previous


    async def delete_project(self, project_id: str) -> None:
        project = await self.get_by_id(project_id)
        project_collection_exists = self.vector_store_service.exists(project.vector_collection_name)
        if project_collection_exists:
            self.vector_store_service.delete(project.vector_collection_name)
        await self.chunk_repository.delete_by_project_id(project_id)
        await self.asset_repository.delete_by_project_id(project_id)
        self.storage_service.delete(Path(self.get_project_path(project_id)))
        await self.project_repository.delete(project_id)
        
        
        
       