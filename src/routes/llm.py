from fastapi import APIRouter, Depends
from store.llm.llm_strategy import ILLMStrategy
from dependencies.llm import get_generation_client, get_embedding_client
from logging import getLogger
from api_schemas.llm import QuestionRequest, EmbedRequest
from pydantic import BaseModel, Field
from typing import List
from store.vector_db.vectory_db_strategy import IVectorDBStrategy
from dependencies.vector_db import get_vector_db_client
from store.llm.enum import InputType
from controllers.chat_controller import ChatController
from fastapi.responses import JSONResponse
from fastapi import status
from enums.shared import SharedMessages
from exceptions.chat_exception import ChatException
from exceptions.shared import NotFoundException
logger = getLogger("uvicorn.error")

class GenerateRequest(BaseModel):
    project_id: str
    question: str = Field(min_length=1)
    input_type: InputType = Field(default=InputType.QUERY)
    chat_history: List[dict] | None = None
    limit: int =  10

llm_router = APIRouter(
    prefix="/api/v1",
    tags=["api_v1", "chat"],
)


@llm_router.post("/generate")
async def generate(
    request: GenerateRequest,
    ChatController: ChatController = Depends(ChatController),
):

    try:
        response = await ChatController.chat(
            project_id=request.project_id, 
            question=request.question, 
            chat_history=request.chat_history, 
            limit=request.limit
        )

        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": SharedMessages.SUCCESSFUL_OPERATION.value,
                "response": response
            })
    except ChatException as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={
                "message": e.message
            }
        )

    except NotFoundException as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND, 
            content={
                "message": e.message
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": SharedMessages.INTERNAL_SERVER_ERROR.value
            })
    
    





