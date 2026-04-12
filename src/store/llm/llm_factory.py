from re import S
from store.llm.enum import LLMProvider
from store.llm.providers.openai import OpenAIProvider
from store.llm.providers.cohere import CohereProvider
from store.llm.providers.claude import ClaudeProvider
from store.llm.providers.groq import GroqProvider
from store.llm.llm_strategy import ILLMStrategy
from exceptions.shared import NotFoundException
from store.llm.providers.gemini import GeminiProvider

class LLMFactory:
    _providers = {
        LLMProvider.OPENAI: OpenAIProvider,
        LLMProvider.COHERE: CohereProvider,
        LLMProvider.CLAUDE: ClaudeProvider,
        LLMProvider.GROQ: GroqProvider,
        LLMProvider.GEMINI: GeminiProvider,
    }

    def __init__(self, settings: dict):
        self.settings = settings

   
    def create(self, provider:str) -> ILLMStrategy:
        provider = self._providers[provider]
        if not provider:
            raise NotFoundException(f"Unsupported llm provider: {provider}")
        return provider(settings=self.settings)