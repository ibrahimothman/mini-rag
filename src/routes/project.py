from fastapi import APIRouter, Depends
import logging
from api_schemas.project import ProjectCreateRequest
from controllers.project_controller import ProjectController
from enums.project import ProjectMessages
from fastapi.responses import JSONResponse
from fastapi import status
from exceptions.project import ProjectCreationException, ProjectNotFoundException
from api_schemas.project import ProjectResponse
from enums.shared import SharedMessages
from fastapi import Query
from api_schemas.shared import PaginationRequest, SortRequest
from api_schemas.shared import PaginatedResponse
from api_schemas.asset import AssetResponse
from exceptions.project import ProjectDeletionException
from exceptions.shared import NotFoundException
logger = logging.getLogger("uvicorn.error")

project_router = APIRouter(
    prefix="/api/v1/project",
    tags=["api_v1", "project"],
)

@project_router.post("/create")
async def create_project(
    project_controller: ProjectController = Depends(ProjectController),
):
    try:
        project = await project_controller.create_project()
        return ProjectResponse.model_validate(project.model_dump())
    
    except ProjectCreationException as e:
        logger.error(f"Error creating project: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": e.message})
    except Exception as e:
        logger.error(f"Error creating project: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": ProjectMessages.PROJECT_CREATION_FAILED.value})


@project_router.get("/{project_id}")
async def get_project(
    project_id: str,
    with_assets: bool = Query(default=0),
    project_controller: ProjectController = Depends(ProjectController),
):
    try:   
        project, assets = await project_controller.get_by_id_with_assets(project_id)
        return {
            "project": ProjectResponse.model_validate(project.model_dump()),
            "assets": [AssetResponse.model_validate(asset.model_dump()) for asset in assets],
            "total_assets": len(assets),
        }
    except ProjectNotFoundException as e:
        logger.error(f"Error getting project: {e}")
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"message": e.message})
    except Exception as e:
        logger.error(f"Error getting project: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": SharedMessages.INTERNAL_SERVER_ERROR.value})
        
@project_router.get("/")
async def get_projects(
    project_controller: ProjectController = Depends(ProjectController),
    pagination: PaginationRequest = Depends(),
    sort: SortRequest = Depends(),
):

    total, projects, pages, has_next, has_previous = await project_controller.get_projects(pagination, sort)
    return PaginatedResponse(
        items=[ProjectResponse.model_validate(project.model_dump()) for project in projects],
        total=total,
        page=pagination.page,
        limit=pagination.limit,
        pages=pages,
        has_next=has_next,
        has_previous=has_previous
    )

@project_router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    project_controller: ProjectController = Depends(ProjectController),
):
    try:
        await project_controller.delete_project(project_id)
        return JSONResponse(status_code=status.HTTP_200_OK, content={"message": SharedMessages.SUCCESSFUL_OPERATION.value})

    except NotFoundException as e:
        logger.error(f"Error deleting project: {e}")
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"message": e.message})
   
    except Exception as e:
        logger.error(f"Error deleting project: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": SharedMessages.INTERNAL_SERVER_ERROR.value})