class ProjectCreationException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class ProjectNotFoundException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class ProjectDeletionException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

        