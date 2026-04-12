from fastapi import APIRouter, Depends
from controllers import ConverstaionController
from logging import getLogger
from fastapi.responses import JSONResponse
from fastapi import status
from enums.shared import SharedMessages
from exceptions.shared import NotFoundException, InvalidIdException
from api_schemas import ConversationMessageRequest
import traceback
logger = getLogger("uvicorn.error")



conversation_router = APIRouter(
    prefix="/api/v1",
    tags=["api_v1", "conversations"],
)

@conversation_router.post("/conversations/{project_id}")
async def create_conversation(
    project_id: str,
    conversation_controller: ConverstaionController = Depends(ConverstaionController),
):
    try:
        conversation = await conversation_controller.create_conversation(project_id=project_id)
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": SharedMessages.SUCCESSFUL_OPERATION.value,
                "response": conversation.model_dump(mode="json")
            }
        )

    except InvalidIdException as e:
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
            }
        )

@conversation_router.post("/conversations/{conversation_id}/messages")
async def handle_conversation_messages(
    conversation_id: str,
    request: ConversationMessageRequest,
    conversation_controller: ConverstaionController = Depends(ConverstaionController),
):
    try:
        response = await conversation_controller.handle_conversation_messages(
            conversation_id=conversation_id, 
            question=request.question
        )
        return JSONResponse(
            status_code=status.HTTP_200_OK, 
            content={
                "message": SharedMessages.SUCCESSFUL_OPERATION.value,
                "response": response
            }
        )
    except Exception as e:
        logger.error(f"Error handling conversation messages: {traceback.format_exc()}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            content={
                "message": SharedMessages.INTERNAL_SERVER_ERROR.value
            }
        )

# @llm_router.post("/conversations/{project_id}")
# async def generate(
#     request: GenerateRequest,
#     ChatController: ChatController = Depends(ChatController),
# ):

#     try:
#         response = await ChatController.chat(
#             project_id=request.project_id, 
#             question=request.question, 
#             chat_history=request.chat_history, 
#             limit=request.limit
#         )

#         return JSONResponse(
#             status_code=status.HTTP_200_OK, 
#             content={
#                 "message": SharedMessages.SUCCESSFUL_OPERATION.value,
#                 "response": response
#             })
#     except ChatException as e:
#         return JSONResponse(
#             status_code=status.HTTP_400_BAD_REQUEST, 
#             content={
#                 "message": e.message
#             }
#         )

#     except NotFoundException as e:
#         return JSONResponse(
#             status_code=status.HTTP_404_NOT_FOUND, 
#             content={
#                 "message": e.message
#             }
#         )
#     except Exception as e:
#         return JSONResponse(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
#             content={
#                 "message": SharedMessages.INTERNAL_SERVER_ERROR.value
#             })
    
    





