from abc import ABC, abstractmethod
from store.llm.enum import InputType

class ILLMStrategy(ABC):

    @abstractmethod
    def generate_text(
        self, 
        prompt: str,
        messages: list[dict],
        temperature: float | None = None,
        max_output_tokens: int | None = None,
        
    ) -> str:
        pass


    @abstractmethod
    def set_generation_model_id(self, model_id: str):
        pass

    @abstractmethod
    def set_embedding_model_id(self, model_id: str, dimensions: int):
        pass

    @abstractmethod
    def embed_texts(self, texts: list[str], input_type: InputType | None = None, metadata: list[dict] | None = None) -> list[list[float]] | None:
        pass

    @abstractmethod
    def construct_prompt(self, prompt: str, role: str):
        pass

   

   