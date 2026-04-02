from .base_controller import BaseController
import os
from models.project import Project
from repositories.project_repository import ProjectRepository
from logging import getLogger
from exceptions.project import ProjectCreationException, ProjectNotFoundException
from enums.project import ProjectMessages
from api_schemas.shared import PaginationRequest, SortRequest
from api_schemas.project import ProjectFilterRequest

logger = getLogger("uvicorn.error.project_controller")

class ProjectController(BaseController):
    def __init__(self):
        super().__init__()
        self.project_repository = ProjectRepository() 


    def get_project_path(self, project_id: str) -> str:
        project_path = os.path.join(self.uploads_base_path, project_id)
        if not os.path.exists(project_path):
            os.makedirs(project_path, exist_ok=True)
        return project_path


    async def find_or_create_project(self, project_id: str) -> Project:
        try:
            return await self.project_repository.find_or_create_project(project_id)
        except Exception as e:
            logger.error(f"Error finding or creating project: {e}")
            raise ProjectCreationException(ProjectMessages.PROJECT_CREATION_FAILED.value)


    async def get_project_by_id(self, project_id: str) -> Project:
        project = await self.project_repository.get_project_by_id(project_id)
        if not project:
            raise ProjectNotFoundException(ProjectMessages.PROJECT_NOT_FOUND.value)
        return project

    async def get_projects(self, pagination: PaginationRequest, sort: SortRequest, filters: ProjectFilterRequest | None = None) -> list[Project]:
        total, projects = await self.project_repository.get_all(pagination, sort, filters)
        
        pages = total // pagination.limit + (1 if total % pagination.limit > 0 else 0)
        has_next = pagination.page < pages
        has_previous = pagination.page > 1

        return total, projects, pages, has_next, has_previous
        
       