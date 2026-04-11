from pydantic import BaseModel
from typing import Optional
from enums.asset_enum import AssetProcessingStatus
from datetime import datetime

class AssetProcessRequest(BaseModel):
    assets_ids: list[str] | None = None
    chunk_size: int | None = None
    overlap_size: int | None = None
    embedding_dimensions: int | None = None

class AssetResponse(BaseModel):
    id: str
    name: str
    project_id: str
    processing_status: AssetProcessingStatus
    asset_type: str
    created_at: datetime
    updated_at: datetime
    processed_at: datetime | None = None
    chunk_count: int | None = None

