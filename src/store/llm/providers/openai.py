from store.llm.llm_strategy import ILLMStrategy
from openai import OpenAI
import logging
from store.llm.enum import RoleEnum
from store.llm.llm_exception import LLMGenerationException
from store.llm.llm_exception import LLMEmbeddingException

class OpenAIProvider(ILLMStrategy):
    def __init__(self, settings: dict):
        self.api_key = settings.OPENAI_API_KEY
        self.api_url = settings.OPENAI_API_URL
        self.default_input_max_characters = settings.DEFAULT_INPUT_MAX_CHARACTERS
        self.default_output_max_tokens = settings.DEFAULT_OUTPUT_MAX_TOKENS
        self.default_temperature = settings.DEFAULT_TEMPERATURE
        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_dimensions = None
        self.client = OpenAI(
            api_key=self.api_key, 
            base_url=self.api_url,
        )
        self.logger = logging.getLogger(__name__)


    def set_generation_model_id(self, model_id: str):
        self.generation_model_id = model_id   

    def set_embedding_model_id(self, model_id: str, dimensions: int):
        self.embedding_model_id = model_id
        self.embedding_dimensions = dimensions

    def generate_text(self, prompt: str, messages: list[dict], temperature: float | None = None, max_output_tokens: int | None = None) -> str:
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            raise LLMGenerationException("OpenAI client not initialized")

        if not self.generation_model_id:
            self.logger.error("Generation model not initialized")
            raise LLMGenerationException("Generation model not initialized")

        messages.append(
            self.construct_prompt(prompt, RoleEnum.USER)
        )

        try:
            response = self.client.responses.create(
                model=self.generation_model_id,
                input=messages,
                max_output_tokens=max_output_tokens or self.default_output_max_tokens,
                temperature=temperature or self.default_temperature
            )

        except Exception as e:
            self.logger.error(f"Failed to generate text using OpenAI: {e}")
            raise LLMGenerationException(f"Failed to generate text using OpenAI: {e}")

        if not response or not response.output_text:
            self.logger.error("Failed to generate text using OpenAI")
            raise LLMGenerationException("Failed to generate text using OpenAI")
        
        return response.output_text   


    def embed_text(self, text: str, document_type: str | None = None) -> list[float] | None:
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            raise LLMEmbeddingException("OpenAI client not initialized")

        if not self.embedding_model_id:
            self.logger.error("Embedding model not initialized")
            raise LLMEmbeddingException("Embedding model not initialized")

        response = self.client.embeddings.create(
            input=self._process_text(text),
            model=self.embedding_model_id
        )

        if not response or not response.data or not response.data[0] or not response.data[0].embedding:
            self.logger.error("Failed to embed text using OpenAI")
            raise LLMEmbeddingException("Failed to embed text using OpenAI")
        
        return response.data[0].embedding


    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self._process_text(prompt)
        }


    def _process_text(self, text: str) -> str:
        return text[:self.default_input_max_characters].strip()

