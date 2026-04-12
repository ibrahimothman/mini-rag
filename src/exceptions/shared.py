class InternalServerErrorException(Exception):
    def __init__(self, message: str = "Something went wrong, please try again later."):
        self.message = message
        super().__init__(self.message)

class NotFoundException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class InvalidIdException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)