from beanie import Document, Indexed, PydanticObjectId
from datetime import datetime
from pydantic import Field
from typing import Annotated, Optional
from enums.asset_enum import AssetStatus

class Asset(Document):
    name: str
    project_id: Annotated[PydanticObjectId, Indexed()]
    path: str
    asset_type: str
    size: int | None = None
    status: AssetStatus = AssetStatus.UPLOADED
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    chunk_count: int | None = None
    processed_at: Optional[datetime] = None


    class Settings:
        name = "assets"
        is_root = True