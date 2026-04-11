from typing import Type, Generic
from beanie import Document
from utils.config import get_settings
from logging import getLogger
from beanie import PydanticObjectId
from exceptions.shared import NotFoundException

logger = getLogger("uvicorn.error.base_repository")

class BaseRepository[T: Document]:
    def __init__(self, model: type[T]):
        self.model = model
        self.settings = get_settings()

    def _get_sort_fields(self) -> dict:
        return {}

    def _resolve_sort_field(self, sort_by: str) -> str:
        sort_fields = self._get_sort_fields()

        return sort_fields.get(
            sort_by,
            getattr(self.model, "created_at", None)
        )

    def _to_object_id(self, id: str) -> PydanticObjectId:
        try:
            return PydanticObjectId(id)
        except Exception as e:
            logger.error(f"Error converting id to object id: {e}")
            raise NotFoundException(f"Invalid id: {id}")

        
       
