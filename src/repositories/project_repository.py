# Project repository class for project related db operations

from pymongo import ASCENDING, DESCENDING
from repositories.base_repository import BaseRepository
from models.project import Project
from api_schemas.shared import PaginationRequest, SortRequest
from api_schemas.project import ProjectFilterRequest
from logging import getLogger
from beanie import PydanticObjectId
from exceptions.project import ProjectNotFoundException
from enums.project import ProjectMessages
from exceptions.shared import NotFoundException
import traceback
logger = getLogger("uvicorn.error.project_repository")

class ProjectRepository(BaseRepository[Project]):
    def __init__(self):
        super().__init__(Project)

    def _get_sort_fields(self) -> dict:
        return {
            "created_at": Project.created_at,
            # "id": Project.id,
        }

    async def resolve(self, project_id: str | None = None) -> Project:
        if project_id:
            return await self.get_by_id(self._to_object_id(project_id))
        else:
            return await self.create(Project())

    async def create(self, project: Project) -> Project:
        return await project.insert()

    async def delete(self, project_id: str) -> None:
        project = await self.get_by_id(project_id)
        await project.delete()

    async def get_by_id(self, project_id: str) -> Project:
        project = await Project.find_one(Project.id == self._to_object_id(project_id))
        if not project:
            raise NotFoundException(ProjectMessages.PROJECT_NOT_FOUND.value)
        return project

    async def get_all(
        self,
        pagination: PaginationRequest,
        sort: SortRequest,
        filters: ProjectFilterRequest | None = None,
    ) -> tuple[int, list[Project]]:

        # 1. build the query
        query = Project.find()

        # 2. apply filters

        # 3. count total
        total = await query.count()

        # 4. apply sorting
        sort_field = self._resolve_sort_field(sort.sort_by)
        
        sort_order = ASCENDING if sort.sort_order == "asc" else DESCENDING
        query = query.sort([(sort_field, sort_order)])

        # 5. apply pagination
        skip = (pagination.page - 1) * pagination.limit
        projects = await query.skip(skip).limit(pagination.limit).to_list()

        return total, projects



    



