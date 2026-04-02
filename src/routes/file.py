from fastapi import APIRouter, Depends, UploadFile, status
from utils.config import get_settings, Settings
from controllers import FileUploadController, FileProcessController
from fastapi.responses import JSONResponse
from enums.file_enum import FileMessages
import logging
from api_schemas.file import FileProcessRequest
from exceptions.file_exception import (
    FileContentException,
    FileNotFoundException,
    FileProcessingException,
    FileUploadException,
    FileValidationException,
    FileAlreadyProcessedException,
)


logger = logging.getLogger("uvicorn.error")

file_router = APIRouter(
    prefix="/api/v1/file",
    tags=["api_v1", "file"],
)

@file_router.post("/upload/{project_id}")
async def upload_file(
    project_id: str, 
    file: UploadFile, 
    file_upload_controller: FileUploadController = Depends(FileUploadController),
    ):
    
    try:  
        project_id, file_id = await file_upload_controller.handle_upload(project_id, file)
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": FileMessages.FILE_UPLOADED_SUCCESSFULLY.value, 
                "file_id": file_id,
                "project_id": project_id
            }
        )
    except FileValidationException as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={
                "message": e.message
            }
        )
    except FileUploadException as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": e.message
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": FileMessages.FILE_UPLOAD_FAILED.value
            }
        )
    

@file_router.post("/process/{project_id}")
async def process_file(
    project_id: str,
    request: FileProcessRequest,
    file_process_controller: FileProcessController = Depends(FileProcessController),
    ):
    
    try:
        result = await file_process_controller.handle_chunking(
            project_id,
            request.file_id,
            request.chunk_size,
            request.overlap_size
        )

        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": FileMessages.FILE_PROCESSING_SUCCESSFULLY.value,
                **result
            }
        )
    except FileNotFoundException as e:
        logger.error(f"File not found: {e}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND, 
            content={
                "message": e.message
            }
        )
    except FileContentException as e:
        logger.error(f"File content exception: {e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={
                "message": e.message
            }
        )
    except FileProcessingException as e:
        logger.error(f"File processing exception: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": e.message
            }
        )

    except FileAlreadyProcessedException as e:
        logger.error(f"File already processed: {e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={
                "message": e.message
            }
        )
    except Exception as e:
        logger.error(f"Error processing file: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": FileMessages.FILE_PROCESSING_FAILED.value
            }
        )