from store.llm.llm_strategy import ILLMStrategy
from google import genai
from google.genai import types
import logging
from store.llm.enum import CohereEnum, InputType, RoleEnum
from store.llm.llm_exception import LLMGenerationException, LLMEmbeddingException
from typing import List
import numpy as np
from numpy.linalg import norm


class GeminiProvider(ILLMStrategy):

    

    def __init__(self, settings: dict):
        self.api_key = settings.GEMINI_API_KEY
        self.default_input_max_characters = settings.DEFAULT_INPUT_MAX_CHARACTERS
        self.default_output_max_tokens = settings.DEFAULT_OUTPUT_MAX_TOKENS
        self.default_temperature = settings.DEFAULT_TEMPERATURE
        self.generation_model_id = settings.GENERATION_MODEL_ID
        self.embedding_model_id = settings.EMBEDDING_MODEL_ID
        self.embedding_dimensions = settings.EMBEDDING_DIMENSIONS
        self.batch_size = settings.EMBEDDING_BATCH_SIZE
        self.client = genai.Client(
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
            self.logger.error("Gemini client not initialized")
            raise LLMGenerationException("Gemini client not initialized")

        if not self.generation_model_id:
            self.logger.error("Generation model not initialized")
            raise LLMGenerationException("Generation model not initialized")

        

        messages.append(
            self.construct_prompt(prompt, RoleEnum.USER)
        )

        
        response = self.client.models.generate_content(
            model=self.generation_model_id,
            config=types.GenerateContentConfig(
                system_instruction=messages[0]["content"],
                temperature=1,
                max_output_tokens=max_output_tokens or self.default_output_max_tokens,
            ),
            contents=[
                {"role": msg["role"], "parts": [{"text": msg["content"]}]}
                for msg in messages[1:]
            ]
            # max_output_tokens=max_output_tokens or self.default_output_max_tokens,
        )
        

        if not response or not response.text:
            self.logger.error("Failed to generate text using Groq")
            raise LLMGenerationException("Failed to generate text using Groq")
        
        return response.text


    def embed_texts(self, texts: List[str], input_type: InputType = InputType.QUERY, metadata: list[dict] | None = None) -> list[list[float]] | None:
        if not self.client:
            self.logger.error("Gemini client not initialized")
            raise LLMEmbeddingException("Gemini client not initialized")
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model not initialized")
            raise LLMEmbeddingException("Embedding model not initialized")
        
        embeddings = []
        # embed in batches. Max 100 requests at a time as per Gemini API docs
        for i in range(0, len(texts), self.batch_size):
            batch_texts = texts[i:i + self.batch_size]
            batch_metadata = metadata[i:i + self.batch_size] if metadata else None
            batch_formatted_texts = self._format_texts_for_embedding(batch_texts, input_type, batch_metadata)
            response = self.client.models.embed_content(
                model=self.embedding_model_id,
                contents=batch_formatted_texts,
                config=types.EmbedContentConfig(output_dimensionality=self.embedding_dimensions)
            )

            if not response or not response.embeddings:
                self.logger.error("Failed to embed text using Gemini")
                raise LLMEmbeddingException("Failed to embed text using Gemini")
            
            for embedding_obj in response.embeddings:
                normalized_embedding = self._normalize_embedding(embedding_obj.values)
                embeddings.append(normalized_embedding)
            
        return embeddings




    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self._process_text(prompt)
        }


    def _process_text(self, text: str) -> str:
        return text[:self.default_input_max_characters].strip()


    def _prepare_document(self, text: str, title: str | None = None) -> str:
        return f"title: {title} | text: {self._process_text(text)}"     

    def _prepare_query(self, text: str) -> str:
        return f"task: search result | query: {self._process_text(text)}"


    def _normalize_embedding(self, embedding: list[float]) -> list[float]:
        embedding_values_np = np.array(embedding)
        normed_embedding = embedding_values_np / np.linalg.norm(embedding_values_np)
        return normed_embedding.tolist()

    
    # the function is used to prepare the texts before embeddings
    def _format_texts_for_embedding(self, texts: list[str], input_type: InputType, metadata: list[dict] | None) -> list[str]:
        formatted_texts = []
        for i, text in enumerate(texts):
            meta = metadata[i] if metadata else {}
            if input_type == InputType.DOCUMENT:
                formatted_texts.append(self._prepare_document(text, meta.get("title")))
            else:
                formatted_texts.append(self._prepare_query(text))
        return formatted_texts

