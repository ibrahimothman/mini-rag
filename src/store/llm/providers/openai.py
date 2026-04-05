from store.llm.llm_strategy import ILLMStrategy
from openai import OpenAI
import logging
from store.llm.enum import OpenAIEnum


class OpenAIProvider(ILLMStrategy):
    def __init__(
        self,
        api_key: str, 
        api_url: str | None = None, # if using openai via other providers like azure, you can set the api url here
        default_input_max_tokens: int = 1000,
        default_output_max_tokens: int = 1000,
        default_temperature: float = 0.1,
    ):
        self.api_key = api_key
        self.api_url = api_url
        self.default_input_max_tokens = default_input_max_tokens
        self.default_output_max_tokens = default_output_max_tokens
        self.default_temperature = default_temperature
        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_dimensions = None
        self.client = OpenAI(
            api_key=self.api_key, 
            api_url=self.api_url,
        )
        self.logger = logging.getLogger(__name__)


    def set_embedding_model_id(self, model_id: str):
        self.embedding_model_id = model_id   

    def set_generation_model_id(self, model_id: str, dimensions: int):
        self.generation_model_id = model_id
        self.embedding_dimensions = dimensions

    def generate_text(self, prompt: str, messages: list[dict], temperature: float | None = None, max_output_tokens: int | None = None) -> str:
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return None

        if not self.generation_model_id:
            self.logger.error("Generation model not initialized")
            return None

        if not max_output_tokens:
            max_output_tokens = self.default_output_max_tokens

        if not temperature:
            temperature = self.default_temperature

        messages.append(
            self.construct_prompt(prompt, OpenAIEnum.ROLE_USER)
        )

        response = self.client.responses.create(
            model=self.generation_model_id,
            input=messages,
            max_tokens=max_output_tokens,
            temperature=temperature
        )

        if not response or not response.output_text:
            self.logger.error("Failed to generate text using OpenAI")
            return None
        
        return response.output_text


    def embed_text(self, text: str, document_type: str | None = None) -> list[float] | None:
        if not self.client:
            self.logger.error("OpenAI client not initialized")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model not initialized")
            return None

        response = self.client.embeddings.create(
            input=text,
            model=self.embedding_model_id
        )

        if not response or not response.data or not response.data[0] or not response.data[0].embedding:
            self.logger.error("Failed to embed text using OpenAI")
            return None
        
        return response.data[0].embedding


    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self._process_text(prompt)
        }


    def _process_text(self, text: str) -> str:
        return text[:self.default_input_max_tokens].strip()

