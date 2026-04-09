from exceptions.chat_exception import ChatException
from .base_controller import BaseController
from dependencies.llm import get_embedding_client, get_generation_client
from dependencies.vector_db import get_vector_db_client
from logging import getLogger
import traceback


class ChatController(BaseController):
    def __init__(self):
        super().__init__()
        self.embedding_client = get_embedding_client()
        self.vector_db_client = get_vector_db_client()
        self.generation_client = get_generation_client()
        self.logger = getLogger(__name__)

    def chat(self, question: str, chat_history: list[dict]) -> str:
  

        try:
            # 1. Embed the prompt
            embeddings = self.embedding_client.embed_texts(
                texts=[question],
            )

            # 2. Search the vector db
            search_results = self.vector_db_client.search_by_vector(
                collection_name="docs",
                vector=embeddings[0],
                limit=10,
            )


            points = search_results.points

            # build context
            context = "\n\n".join([
                f"[{index + 1}] {point.payload['text']}"
                for index, point in enumerate(points)
            ])

            # 4. build system message with context
            system_message = """You are a document assistant. Your ONLY job is to answer questions using the provided context.

            STRICT RULES:
            - Answer ONLY from the context provided. Nothing else.
            - If the answer is not in the context, respond EXACTLY with: "I don't have enough information to answer this question."
            - NEVER use your own knowledge, training data, or make assumptions.
            - NEVER say phrases like "generally", "typically", "usually" — these indicate you are using outside knowledge.
            - If the context partially answers the question, share only what the context says and stop.
            - Do not infer, guess, or extrapolate beyond what is explicitly stated in the context.

            Any answer not directly supported by the context is a violation of these rules.
          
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
                messages=chat_history,
            )
            self.logger.error(f"points: {points[0].payload}")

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
        except Exception as e:
            self.logger.error(f"Error generating text: {traceback.format_exc()}")
            raise ChatException(f"Error generating text")