from fastapi import APIRouter, Depends, UploadFile, status, File, Form
from controllers import AssetUploadController, AssetProcessController, AssetController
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
    AssetProcessingException,
    AssetStorageException,
    AssetDeletionException
)
import traceback
from exceptions.project import ProjectNotFoundException
from enums.shared import SharedMessages
from exceptions.shared import NotFoundException
from repositories.asset_repository import AssetRepository
from exceptions.db_exception import DBException
from enums.asset_enum import AssetProcessingStatus
from pydantic import BaseModel
from api_schemas.asset import AssetResponse



logger = logging.getLogger("uvicorn.error")

asset_router = APIRouter(
    prefix="/api/v1/assets",
    tags=["api_v1", "assets"],
)

@asset_router.post("/upload")
async def upload_file(
    project_id: str | None = Form(None), 
    file: UploadFile = File(...), 
    asset_upload_controller: AssetUploadController = Depends(AssetUploadController),
    ):

    failed_message = SharedMessages.FAILED_OPERATION.value

    try:  
        result = await asset_upload_controller.handle_upload(project_id, file)
        return {
            "message": SharedMessages.SUCCESSFUL_OPERATION.value, 
            "asset": AssetResponse.model_validate(result.model_dump(mode="json"))
        }

    except NotFoundException as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND, 
            content={
                "message": failed_message,
                "error": e.message
            }
        )
    except AssetValidationException as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={
                "message": failed_message,
                "error": e.message
            }
        )

    except AssetStorageException as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": failed_message,
                "error": e.message
            }
        )
    except AssetUploadException as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": failed_message,
                "error": e.message
            }
        )
    except Exception as e:
        logger.error(f"Error uploading asset: {traceback.format_exc()}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": SharedMessages.INTERNAL_SERVER_ERROR.value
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
            request.assets_ids,
            request.chunk_size,
            request.overlap_size,
            request.embedding_dimensions
        )

        
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": "Assets processing done",
                **result
            }
        )

    except NotFoundException as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND, 
            content={
                "message": e.message
            }
        )
    except AssetNotFoundException as e:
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


@asset_router.delete("/delete/{asset_id}")
async def delete_asset(
    asset_id: str,
    asset_controller: AssetController = Depends(AssetController),
    ):
    
    try:
        await asset_controller.handle_delete(asset_id)
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": AssetMessages.ASSET_DELETION_SUCCESSFULLY.value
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

    except AssetDeletionException as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": e.message
            }
        )
    except Exception as e:
        logger.error(f"Error deleting asset: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": AssetMessages.ASSET_DELETION_FAILED.value
            }
        )


class AssetUpdateRequest(BaseModel):
    status: AssetProcessingStatus

@asset_router.put("/{asset_id}")
async def update_asset(
    asset_id: str,
    request: AssetUpdateRequest,
    asset_repository: AssetRepository = Depends(AssetRepository),
    ):
    
    try:
        await asset_repository.update(asset_id, request.model_dump())
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": SharedMessages.SUCCESSFUL_OPERATION.value,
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
    except DBException as e:
        logger.error(f"Error updating asset: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": e.message
            }
        )
    except Exception as e:
        logger.error(f"Error updating asset: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "message": SharedMessages.INTERNAL_SERVER_ERROR.value
            }
        )