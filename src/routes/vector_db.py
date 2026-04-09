from fastapi import APIRouter, Depends
from store.vector_db.vectory_db_strategy import IVectorDBStrategy
from dependencies.vector_db import get_vector_db_client
from pydantic import BaseModel
from typing import List
from logging import getLogger
from store.vector_db.vector_db_exception import VectorDBException, VectorDBCollectionNotFoundException
from fastapi.responses import JSONResponse
from enums.shared import SharedMessages
from fastapi import status
import traceback
logger = getLogger("uvicorn.info")

class VectorDBCreateRequest(BaseModel):
    collection_name: str
    dimensions: int

class VectorDBInsertRequest(BaseModel):
    data: List[str]
    vectors: List[List[float]]
    ids: List[str] | None = None
    metadata: List[dict] | None = None

class VectorDBSearchRequest(BaseModel):
    query_vector: List[float]
    limit: int | None = 10

class FilterRequest(BaseModel):
    asset_id: str | None = None

vector_db_router = APIRouter(
    prefix="/api/v1/collections",
    tags=["api_v1", "collections"],
)

@vector_db_router.post("/create")
def create_vector_db(
    request: VectorDBCreateRequest,
    vector_db_client: IVectorDBStrategy = Depends(get_vector_db_client),
):
    return vector_db_client.create(
        collection_name=request.collection_name,
        dimensions=request.dimensions,
    )

@vector_db_router.get("/{collection_name}")
def get_vector_db(
    collection_name: str,
    vector_db_client: IVectorDBStrategy = Depends(get_vector_db_client),
):
    try:
        return vector_db_client.info(collection_name=collection_name)
    except VectorDBCollectionNotFoundException as e:
        logger.error(f"Error getting vector db info: {e}")
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"message": e.message})
    except Exception as e:
        logger.error(f"Error getting vector db info: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": "Something went wrong, please try again later."})

@vector_db_router.get("/")
def get_vector_db_list(
    vector_db_client: IVectorDBStrategy = Depends(get_vector_db_client),
):
    return vector_db_client.list()

@vector_db_router.delete("/{collection_name}")
def delete_vector_db(
    collection_name: str,
    vector_db_client: IVectorDBStrategy = Depends(get_vector_db_client),
    filters: FilterRequest = Depends(),
):

    try:
        vector_db_client.delete(collection_name=collection_name, filters=filters.model_dump())
        return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Vector db deleted successfully"})
    except VectorDBCollectionNotFoundException as e:
        logger.error(f"Error deleting vector db: {e}")
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"message": e.message})
    except Exception as e:
        logger.error(f"Error deleting vector db: {traceback.format_exc()}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": SharedMessages.INTERNAL_SERVER_ERROR.value})



@vector_db_router.post("/{collection_name}/insert")
def insert_vector_db(
    collection_name: str,
    request: VectorDBInsertRequest,
    vector_db_client: IVectorDBStrategy = Depends(get_vector_db_client),
):
    try:
        vector_db_client.insert_many(collection_name=collection_name, data=request.data, vectors=request.vectors, ids=request.ids, metadata=request.metadata)
        return JSONResponse(status_code=status.HTTP_200_OK, content={"message": "Vector db inserted successfully"})
    
    except VectorDBException as e:
        logger.error(f"Error inserting vector db: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": e.message})

    except VectorDBCollectionNotFoundException as e:
        logger.error(f"Error inserting vector db: {e}")
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"message": e.message})

    except Exception as e:
        logger.error(f"Error inserting vector db: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={
            "message": "Something went wrong, please try again later."
        })


    

@vector_db_router.post("/{collection_name}/search")
def search_vector_db(
    collection_name: str,
    request: VectorDBSearchRequest,
    vector_db_client: IVectorDBStrategy = Depends(get_vector_db_client),
):
    return vector_db_client.search_by_vector(collection_name=collection_name, vector=request.query_vector, limit=request.limit)
