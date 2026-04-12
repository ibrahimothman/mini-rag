class VectorDBException(Exception):
    def __init__(self, message: str):
        self.message = message

class VectorDBCollectionNotFoundException(VectorDBException):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)