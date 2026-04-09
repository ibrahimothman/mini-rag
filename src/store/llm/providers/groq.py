from store.llm.llm_strategy import ILLMStrategy
from groq import Groq
import logging
from store.llm.enum import CohereEnum, InputType, RoleEnum
from store.llm.llm_exception import LLMGenerationException, LLMEmbeddingException


class GroqProvider(ILLMStrategy):
    def __init__(self, settings: dict):
        self.api_key = settings.GROQ_API_KEY
        self.default_input_max_characters = settings.DEFAULT_INPUT_MAX_CHARACTERS
        self.default_output_max_tokens = settings.DEFAULT_OUTPUT_MAX_TOKENS
        self.default_temperature = settings.DEFAULT_TEMPERATURE
        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_dimensions = None
        self.client = Groq(
            api_key=self.api_key,
        )
        self.logger = logging.getLogger(__name__)


    def set_generation_model_id(self, model_id: str):
        self.generation_model_id = model_id   

    def set_embedding_model_id(self, model_id: str, dimensions: int):
        raise NotImplementedError("Embedding is not supported for Groq")

    def generate_text(self, prompt: str, messages: list[dict], temperature: float | None = None, max_output_tokens: int | None = None) -> str:
        if not self.client:
            self.logger.error("Cohere client not initialized")
            raise LLMGenerationException("Cohere client not initialized")

        if not self.generation_model_id:
            self.logger.error("Generation model not initialized")
            raise LLMGenerationException("Generation model not initialized")

        

        messages.append(
            self.construct_prompt(prompt, RoleEnum.USER)
        )

        response = self.client.chat.completions.create(
            messages=messages,
            model=self.generation_model_id,
            max_tokens=max_output_tokens or self.default_output_max_tokens,
            temperature=temperature or self.default_temperature,
        )

        if not response or not response.choices or not response.choices[0] or not response.choices[0].message or not response.choices[0].message.content:
            self.logger.error("Failed to generate text using Groq")
            raise LLMGenerationException("Failed to generate text using Groq")
        
        return response.choices[0].message.content


    def embed_text(self, text: str, input_type: str | None = None) -> list[float] | None:
        raise NotImplementedError("Embedding is not supported for Groq")


    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self._process_text(prompt)
        }


    def _process_text(self, text: str) -> str:
        return text[:self.default_input_max_characters].strip()

