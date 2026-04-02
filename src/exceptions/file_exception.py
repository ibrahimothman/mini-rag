class FileValidationException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class FileUploadException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class FileProcessingException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class FileNotFoundException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class FileLoaderException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class FileContentException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class FileAlreadyProcessedException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)