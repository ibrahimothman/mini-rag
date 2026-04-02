from typing import Type, Generic
from beanie import Document
from utils.config import get_settings


class BaseRepository[T: Document]:
    def __init__(self, model: type[T]):
        self.model = model
        self.settings = get_settings()

    def _get_sort_fileds(self) -> dict:
        return {}

    def _resolve_sort_field(self, sort_by: str) -> str:
        sort_fields = self._get_sort_fields()

        return sort_fields.get(
            sort_by,
            getattr(self.model, "created_at", None)
        )

        
       
