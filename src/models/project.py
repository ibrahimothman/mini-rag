from beanie import Document, Indexed
from datetime import datetime
from pydantic import Field
from typing import Annotated

class Project(Document):
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    class Settings:
        name = "projects" # MongoDB collection name
        