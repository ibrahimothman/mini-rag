from beanie import Document, Link, Indexed, PydanticObjectId
from datetime import datetime, timezone
from pydantic import Field
from .project import Project
from .assets.asset import Asset
from typing import Annotated
from pydantic import BaseModel
from enums.asset_enum import ChunkStatus


class ChunkMetadata(BaseModel):
    title: str
    page: int = 0
    total_pages: int = 1
    source: str | None = None

    

class Chunk(Document):
    content: str = Field(min_length=1)
    metadata: ChunkMetadata | None = None
    order: int = Field(ge=0)
    status: ChunkStatus = ChunkStatus.CREATED
    asset_id: Annotated[PydanticObjectId, Indexed()]
    project_id: Annotated[PydanticObjectId, Indexed()]
    created_at: datetime = datetime.now(timezone.utc)

    # TODO: think of adding modality: asset can have multiple modalities chunks


    class Settings:
        name = "chunks"      # MongoDB collection name


