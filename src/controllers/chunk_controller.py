from .base_controller import BaseController
from repositories.chunk_repository import ChunkRepository

class ChunkController(BaseController):
    def __init__(self):
        super().__init__()
        self.chunk_repository = ChunkRepository()


        