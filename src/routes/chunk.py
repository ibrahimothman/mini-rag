from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from repositories.chunk_repository import ChunkRepository
from fastapi import status
import logging
import traceback

from enums.shared import SharedMessages


logger = logging.getLogger("uvicorn.error")

chunk_router = APIRouter(
    prefix="/api/v1/chunk",
    tags=["api_v1", "chunk"],
)

@chunk_router.delete("/delete/")
async def delete_chunk(
    chunk_repository: ChunkRepository = Depends(ChunkRepository),
    ):
    
    try:
        await chunk_repository.delete_all()
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": SharedMessages.SUCCESSFUL_OPERATION.value
            }
        )
    except Exception as e:
        logger.error(f"Error deleting chunks: {traceback.format_exc()}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": SharedMessages.FAILED_OPERATION.value
            }
        )