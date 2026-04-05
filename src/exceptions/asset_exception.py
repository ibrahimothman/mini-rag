class AssetValidationException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class AssetUploadException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class AssetProcessingException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class AssetNotFoundException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class AssetLoaderException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class AssetContentException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class AssetAlreadyProcessedException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class AssetProcessingException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)
