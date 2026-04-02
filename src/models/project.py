from beanie import Document, Indexed
from datetime import datetime
from pydantic import Field
from typing import Annotated

class Project(Document):
    project_id: Annotated[str, Field(default="1", min_length=1), Indexed(unique=True)]
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Settings:
        name = "projects" # MongoDB collection name
        