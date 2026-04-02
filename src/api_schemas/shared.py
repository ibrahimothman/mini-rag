from pydantic import BaseModel, Field
from typing import TypeVar

T = TypeVar('T')

class PaginationRequest(BaseModel):
    page: int = Field(default=1, ge=1) # minimum page is 1
    limit: int = Field(default=10, ge=1, le=100) # min 1, max 100 per poge


class SortRequest(BaseModel):
    sort_by: str = Field(default="created_at", description="Field to sort by")
    sort_order: str = Field(default="desc", pattern=r"^(asc|desc)$")

class PaginatedResponse(BaseModel):
    items: list[T]
    total: int
    page: int
    limit: int
    pages: int
    has_next: bool
    has_previous: bool