class LLMException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class LLMGenerationException(LLMException):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class LLMEmbeddingException(LLMException):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)