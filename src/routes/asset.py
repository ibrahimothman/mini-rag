from fastapi import APIRouter, Depends, UploadFile, status, File, Form
from controllers import AssetUploadController, AssetProcessController
from fastapi.responses import JSONResponse
from enums.asset_enum import AssetMessages
import logging
from api_schemas.asset import AssetProcessRequest
from exceptions.asset_exception import (
    AssetContentException, 
    AssetUploadException, 
    AssetValidationException, 
    AssetAlreadyProcessedException,
    AssetNotFoundException,
    AssetProcessingException
)
import traceback
from exceptions.project import ProjectNotFoundException
from enums.project import ProjectMessages


logger = logging.getLogger("uvicorn.error")

asset_router = APIRouter(
    prefix="/api/v1/asset",
    tags=["api_v1", "asset"],
)

@asset_router.post("/upload/")
async def upload_file(
    project_id: str | None = Form(None), 
    file: UploadFile = File(...), 
    asset_upload_controller: AssetUploadController = Depends(AssetUploadController),
    ):
    
    try:  
        result = await asset_upload_controller.handle_upload(project_id, file)
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": AssetMessages.ASSET_UPLOADED_SUCCESSFULLY.value, 
                "asset": result
            }
        )

    except ProjectNotFoundException as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND, 
            content={
                "message": e.message
            }
        )
    except AssetValidationException as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={
                "message": e.message
            }
        )
    except AssetUploadException as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": e.message
            }
        )
    except Exception as e:
        logger.error(f"Error uploading asset: {traceback.format_exc()}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": AssetMessages.ASSET_UPLOAD_FAILED.value
            }
        )
    

@asset_router.post("/process/{project_id}")
async def process_asset(
    project_id: str,
    request: AssetProcessRequest,
    asset_process_controller: AssetProcessController = Depends(AssetProcessController),
    ):
    
    try:
        result = await asset_process_controller.handle_process(
            project_id,
            request.asset_id,
            request.chunk_size,
            request.overlap_size
        )

        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": AssetMessages.ASSET_PROCESSING_SUCCESSFULLY.value,
                **result
            }
        )
    except AssetNotFoundException as e:
        logger.error(f"Asset not found: {e}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND, 
            content={
                "message": e.message
            }
        )
    except AssetContentException as e:
        logger.error(f"Asset content exception: {e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={
                "message": e.message
            }
        )
    except AssetProcessingException as e:
        logger.error(f"Asset processing exception: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": e.message
            }
        )

    except AssetAlreadyProcessedException as e:
        logger.error(f"Asset already processed: {e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={
                "message": e.message
            }
        )
    except Exception as e:
        logger.error(f"Error processing asset: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": AssetMessages.ASSET_PROCESSING_FAILED.value
            }
        )