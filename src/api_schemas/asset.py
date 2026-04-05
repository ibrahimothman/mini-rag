from pydantic import BaseModel
from typing import Optional
from enums.asset_enum import AssetStatus


class AssetProcessRequest(BaseModel):
    asset_id: Optional[str] = None
    chunk_size: Optional[int] = None
    overlap_size: Optional[int] = None

class AssetResponse(BaseModel):
    id: str
    name: str
    project_id: str
    status: AssetStatus
    asset_type: str

