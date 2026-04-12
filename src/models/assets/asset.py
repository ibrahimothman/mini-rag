from beanie import Document, Indexed, PydanticObjectId, after_event, Update
from datetime import datetime, timezone
from pydantic import Field
from typing import Annotated
from enums.asset_enum import AssetProcessingStatus

class Asset(Document):
    name: str
    project_id: Annotated[PydanticObjectId, Indexed()]
    path: str
    asset_type: str
    size: int | None = None
    processing_status: AssetProcessingStatus = AssetProcessingStatus.NOT_STARTED
    created_at: datetime = datetime.now(timezone.utc)
    updated_at: datetime = datetime.now(timezone.utc)
    chunk_count: int | None = None
    processed_at: datetime | None = None


    class Settings:
        name = "assets"
        is_root = True

