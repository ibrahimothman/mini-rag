from beanie import Document, Link, Indexed
from datetime import datetime
from pydantic import Field
from .project import Project
from .file import File
from typing import Annotated

class Chunk(Document):
    chunk_content: str = Field(min_length=1)
    chunk_metadata: dict
    chunk_order: int = Field(ge=0)
    chunk_file_id: Annotated[str, Indexed()]
    chunk_project_id: Annotated[str, Indexed()]
    created_at: datetime = Field(default_factory=datetime.now)

    class Settings:
        name = "chunks"      # MongoDB collection name