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
logger = getLogger("uvicorn.error")

class GenerateRequest(BaseModel):
    question: str = Field(min_length=1)
    input_type: InputType = Field(default=InputType.QUERY)
    chat_history: List[dict] | None = None
    limit: int =  10

llm_router = APIRouter(
    prefix="/api/v1",
    tags=["api_v1", "chat"],
)


@llm_router.post("/generate")
def generate(
    request: GenerateRequest,
    ChatController: ChatController = Depends(ChatController),
):

    try:
        response = ChatController.chat(question=request.question, chat_history=request.chat_history)
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": SharedMessages.SUCCESSFUL_OPERATION.value,
                "response": response
            })
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": SharedMessages.INTERNAL_SERVER_ERROR.value
            })
    
    





