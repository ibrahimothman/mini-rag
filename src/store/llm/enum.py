from enum import Enum
class LLMProvider(str, Enum):
    OPENAI = "openai"
    COHERE = "cohere"

class OpenAIEnum(str, Enum):
    ROLE_SYSTEM = "system"
    ROLE_USER = "user"
    ROLE_ASSISTANT = "assistant"


class CohereEnum(str, Enum):
    ROLE_SYSTEM = "system"
    ROLE_USER = "user"
    ROLE_ASSISTANT = "assistant"
    DOCUMENT = "search_document"
    QUERY = "search_query"  

class InputType(str, Enum):
    DOCUMENT = "document"
    QUERY = "query"

