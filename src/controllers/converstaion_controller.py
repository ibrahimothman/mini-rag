from exceptions.chat_exception import ChatException
from .base_controller import BaseController
from logging import getLogger
import traceback
from repositories.project_repository import ProjectRepository
from store.llm.enum import RoleEnum
from models.conversation import Conversation
from repositories.conversation_repository import ConversationRepository
from api_schemas.shared import PaginationRequest
from repositories.message_repository import MessageRepository
from services import EmbeddingService, VectorStoreService, GenerationService
from models import Message

class ConverstaionController(BaseController):
    def __init__(self):
        super().__init__()
        self.project_repository = ProjectRepository()
        self.conversation_repository = ConversationRepository()
        self.message_repository = MessageRepository()
        self.embedding_service = EmbeddingService()
        self.vector_store_service = VectorStoreService()
        self.generation_service = GenerationService()
        self.logger = getLogger(__name__)


    async def create_conversation(self, project_id: str) -> Conversation:
        project = await self.project_repository.get_by_id(project_id)
        conversation = Conversation(project_id=project.id)
        return await self.conversation_repository.create(conversation)


    async def handle_conversation_messages(self, conversation_id: str, question: str) -> str:
          
        try:
            # 1. get the conversation and project
            conversation = await self.conversation_repository.get_by_id(conversation_id)
            project = await self.project_repository.get_by_id(conversation.project_id)
            collection_name = project.vector_collection_name
            if not collection_name:
                raise ChatException(f"Project {conversation.project_id} has no vector collection name")


            # 2. fetch last N messages from the conversation
            chat_history = await self._get_last_n_messages(conversation_id, self.settings.CHAT_HISTORY_LIMIT)
            self.logger.error(f"Chat history: {chat_history}")

            # 3. Get relevant content from the vector db
            relevant_content = self._get_relevant_content(question, collection_name, self.settings.VECTOR_SEARCH_LIMIT)
            # self.logger.error(f"Relevant content: {relevant_content}")

            # 4. build context
            context = "\n\n".join([
                f"[{index + 1}] {result['text']}"
                for index, result in enumerate(relevant_content)
            ])

            # 5. build system message with context
            system_message = f"""You are a document assistant. Answer questions based on the provided context.

            RULES:
            - Base your answer on the context provided.
            - You may summarize and synthesize information from the context to answer the question.
            - If the context contains relevant information, use it to form a helpful answer.
            - If the answer truly cannot be determined from the context, say "I don't have enough information."
            - Do not use knowledge outside the provided context.

            Context:
            {context}
            """

            chat_history_messages = [
                {"role": message.role, "content": message.content}
                for message in chat_history
            ]

            response = self.generation_service.generate_text(
                prompt=question,
                messages=[
                    {"role": "system", "content": system_message},
                    *chat_history_messages,
                ],
            )

            # 6. create user and model messages
            messages = [
                Message(
                    conversation_id=conversation.id,
                    role=RoleEnum.USER,
                    content=question,

                ),
                Message(
                    conversation_id=conversation.id,
                    role=RoleEnum.ASSISTANT,
                    content=response,
                    source=[
                        {
                            "source": result["metadata"]["source"],
                            "page": result["metadata"]["page"],
                        }
                        for result in relevant_content
                    ]
                )
            ]
            
            await self.message_repository.create_many(messages)
            if not conversation.title:
                await self.conversation_repository.update(conversation.id, {"title": question[:60].strip()})

            return {
                "response": response,
                "sources": relevant_content
            }
        except Exception as e:
            self.logger.error(f"Error handling conversation messages: {traceback.format_exc()}")




    async def _get_last_n_messages(self, conversation_id: str, n) -> list[dict]: 

        results = await self.message_repository.get_by_conversation_id(
            conversation_id, 
            pagination = PaginationRequest(page=1, limit=n)    
        )
        return results.items

    def _get_relevant_content(self, question: str, collection_name: str, limit) -> list[dict]:
        embeddings = self.embedding_service.embed(
            texts=[question],
        )
        search_results = self.vector_store_service.search_by_vector(
            collection_name=collection_name,
            vector=embeddings[0],
            limit=limit,
        )

        # self.logger.error(f"Search results: {search_results}")

        return [
            {
                "index": index + 1,
                "text": result.payload["text"],
                "score": result.score,
                "metadata": {
                    "title": result.payload["title"],
                    "page": result.payload["page"],
                    "total_pages": result.payload["total_pages"],
                    "source": result.payload["source"],
                }
            }
                for index, result in enumerate(search_results)
        ]

    



       