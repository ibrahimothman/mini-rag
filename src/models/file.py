from beanie import Document, Link, Indexed
from datetime import datetime
from pydantic import Field
from .project import Project
from typing import Annotated
from enums.file_enum import FileProcessingType

class File(Document):
    file_id: Annotated[str, Field(min_length=1), Indexed(unique=True)]
    file_path: str = Field(..., min_length=1)
    file_extension: FileProcessingType
    project: Link[Project]
    created_at: datetime = Field(default_factory=datetime.now)

    class Settings:
        name = "files"      # MongoDB collection name