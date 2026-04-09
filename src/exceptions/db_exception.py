class DBInsertException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class DBDeleteException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class DBUpdateException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class DBException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)