from fastapi import APIRouter, Depends, UploadFile, status
from utils.config import get_settings, Settings
from controllers import DataController, ProjectController, ProcessController
from fastapi.responses import JSONResponse
from models import ResponseMessages
import logging
from .schemas import ProcessFileRequest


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
    is_valid, message = data_controller.is_valid_file(file)
    if not is_valid:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"message": message})
    
    # 2. Upload the file with the project id folder and return the file path
    project_path = project_controller.get_project_path(project_id)
    try:
        file_path, file_id = await data_controller.upload_file(project_path, file)
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": ResponseMessages.FILE_UPLOAD_FAILED.value})
    return JSONResponse(status_code=status.HTTP_200_OK, content={"message": ResponseMessages.FILE_UPLOADED_SUCCESSFULLY, "file_id": file_id})    

@data_router.post("/process/{project_id}")
async def process_file(project_id: str, request: ProcessFileRequest):
    file_id = request.file_id
    process_controller = ProcessController(project_id)
    file_content = process_controller.get_file_content(file_id)
    chunks = process_controller.process_file_content(
        file_content, 
        file_id, 
        request.chunk_size, 
        request.overlap_size
    )

    if chunks is None or len(chunks) == 0:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": ResponseMessages.FILE_PROCESSING_FAILED.value
                }
            )
    return chunks        
