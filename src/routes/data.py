from fastapi import APIRouter, Depends, UploadFile, status
from utils.config import get_settings, Settings
from controllers import DataController, ProjectController
from fastapi.responses import JSONResponse
from models import ResponseMessages
import logging

logger = logging.getLogger("uvicorn.error")

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)

@data_router.post("/upload/{project_id}")
async def upload_file(project_id: str, file: UploadFile, settings: Settings = Depends(get_settings)):
    
    data_controller = DataController()
    project_controller = ProjectController()

    # 1. Check if the file is valid
    is_valid, message = data_controller.isValidFile(file)
    if not is_valid:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": message})
    
    # 2. Upload the file with the project id folder and return the file path
    project_path = project_controller.getProjectPath(project_id)
    try:
        file_path = await data_controller.uploadFile(project_path, file)
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": ResponseMessages.FILE_UPLOAD_FAILED.value})
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": ResponseMessages.FILE_UPLOADED_SUCCESSFULLY})    



