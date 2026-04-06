from store.llm.llm_strategy import ILLMStrategy
import cohere
import logging
from store.llm.enum import CohereEnum, InputType
from store.llm.llm_exception import LLMGenerationException, LLMEmbeddingException


class CohereProvider(ILLMStrategy):
    def __init__(self, settings: dict):
        self.api_key = settings["COHERE_API_KEY"]
        self.default_input_max_characters = settings["DEFAULT_INPUT_MAX_CHARACTERS"]
        self.default_output_max_tokens = settings["DEFAULT_OUTPUT_MAX_TOKENS"]
        self.default_temperature = settings["DEFAULT_TEMPERATURE"]
        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_dimensions = None
        self.client = cohere.ClientV2(
            api_key=self.api_key, 
        )
        self.logger = logging.getLogger(__name__)


    def set_generation_model_id(self, model_id: str):
        self.generation_model_id = model_id   

    def set_embedding_model_id(self, model_id: str, dimensions: int):
        self.embedding_model_id = model_id
        self.embedding_dimensions = dimensions

    def generate_text(self, prompt: str, messages: list[dict], temperature: float | None = None, max_output_tokens: int | None = None) -> str:
        if not self.client:
            self.logger.error("Cohere client not initialized")
            raise LLMGenerationException("Cohere client not initialized")

        if not self.generation_model_id:
            self.logger.error("Generation model not initialized")
            raise LLMGenerationException("Generation model not initialized")

        if not max_output_tokens:
            max_output_tokens = self.default_output_max_tokens

        if not temperature:
            temperature = self.default_temperature

        messages.append(
            self.construct_prompt(prompt, CohereEnum.ROLE_USER)
        )

        response = self.client.chat(
            model=self.generation_model_id,
            messages=messages,
            max_tokens=max_output_tokens,
            temperature=temperature
        )

        if not response or not response.message or not response.message.content or not response.message.content[0] or not response.message.content[0].text:
            self.logger.error("Failed to generate text using Cohere")
            raise LLMGenerationException("Failed to generate text using Cohere")
        
        return response.message.content[0].text


    def embed_text(self, text: str, input_type: str | None = None) -> list[float] | None:
        if not self.client:
            self.logger.error("Cohere client not initialized")
            raise LLMEmbeddingException("Cohere client not initialized")

        if not self.embedding_model_id:
            self.logger.error("Embedding model not initialized")
            raise LLMEmbeddingException("Embedding model not initialized")

        input_type = CohereEnum.QUERY if input_type == InputType.QUERY else CohereEnum.DOCUMENT

        response = self.client.embed(
            texts=[self._process_text(text)],
            model=self.embedding_model_id,
            input_type=input_type,
            output_dimension=self.embedding_dimensions,
            embedding_types=["float"],
        )

        if not response or not response.embeddings or not response.embeddings or not response.embeddings.float:
            self.logger.error("Failed to embed text using Cohere")
            raise LLMEmbeddingException("Failed to embed text using Cohere")
        
        return response.embeddings.float[0]


    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self._process_text(prompt)
        }


    def _process_text(self, text: str) -> str:
        return text[:self.default_input_max_characters].strip()

