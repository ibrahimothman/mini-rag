# Project repository class for project related db operations

from pymongo import ASCENDING, DESCENDING
from repositories.base_repository import BaseRepository
from api_schemas.shared import PaginationRequest, SortRequest
from models.file import File
from logging import getLogger

logger = getLogger("uvicorn.error.file_repository")

class FileRepository(BaseRepository[File]):
    def __init__(self):
        super().__init__(File)

    # def _get_sort_fields(self) -> dict:
    #     return {}

    async def create_file(self, file: File) -> File:
        return await file.insert()

    async def get_by_id(self, file_id: str) -> File:
        return await File.find_one(File.file_id == file_id)

    


    



