from enum import Enum
class LLMProvider(str, Enum):
    OPENAI = "openai"
    COHERE = "cohere"

class OpenAIEnum(str, Enum):
    ROLE_SYSTEM = "system"
    ROLE_USER = "user"
    ROLE_ASSISTANT = "assistant"


