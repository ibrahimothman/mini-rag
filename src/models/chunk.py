from beanie import Document, Link, Indexed, PydanticObjectId
from datetime import datetime
from pydantic import Field
from .project import Project
from .assets.asset import Asset
from typing import Annotated


class Chunk(Document):
    content: str = Field(min_length=1)
    metadata: dict
    order: int = Field(ge=0)
    asset_id: Annotated[PydanticObjectId, Indexed()]
    project_id: Annotated[PydanticObjectId, Indexed()]
    created_at: datetime = Field(default_factory=datetime.now)


    class Settings:
        name = "chunks"      # MongoDB collection name