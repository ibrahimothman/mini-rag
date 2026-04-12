from enum import Enum
class LLMProvider(str, Enum):
    OPENAI = "openai"
    COHERE = "cohere"
    CLAUDE = "claude"
    GROQ = "groq"
    GEMINI = "gemini"

class RoleEnum(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"

class CohereEnum(str, Enum):
    DOCUMENT = "search_document"
    QUERY = "search_query"  

class InputType(str, Enum):
    DOCUMENT = "document"
    QUERY = "query"

