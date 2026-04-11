from exceptions.chat_exception import ChatException
from .base_controller import BaseController
from dependencies.llm import get_embedding_client, get_generation_client
from dependencies.vector_db import get_vector_db_client
from logging import getLogger
import traceback
from repositories.project_repository import ProjectRepository
from store.llm.enum import RoleEnum

class ChatController(BaseController):
    def __init__(self):
        super().__init__()
        self.embedding_client = get_embedding_client()
        self.vector_db_client = get_vector_db_client()
        self.generation_client = get_generation_client()
        self.project_repository = ProjectRepository()
        self.logger = getLogger(__name__)

    async def chat(self, project_id: str, question: str, chat_history: list[dict], limit: int = 10) -> str:
  

       
        project = await self.project_repository.get_by_id(project_id)
        collection_name = project.vector_collection_name
        if not collection_name:
            raise ChatException(f"Project {project_id} has no vector collection name")

        # 1. Embed the prompt
        embeddings = self.embedding_client.embed_texts(
            texts=[question],
        )

        # 2. Search the vector db
        search_results = self.vector_db_client.search_by_vector(
            collection_name=collection_name,
            vector=embeddings[0],
            limit=limit,
        )


        points = search_results.points

        # build context
        context = "\n\n".join([
            f"[{index + 1}] {point.payload['text']} (score: {point.score})"
            for index, point in enumerate(points)
        ])

        # 4. build system message with context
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

        # 5. generate response
        messages = [
            {"role": "system", "content": system_message},
            *chat_history,  # conversation history if any
        ]


        response = self.generation_client.generate_text(
            prompt=question,
            messages=messages,
        )

        return {
            "response": response,
            "sources": [
                {
                    "index": index + 1,
                    "text": result.payload["text"],
                    "score": result.score,
                    "metadata": {
                        "title": result.payload["title"],
                        "page": result.payload["page"],
                        "total_pages": result.payload["total_pages"],
                    }
                }
                for index, result in enumerate(points)
            ]
        }
        