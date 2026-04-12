from beanie import Document, Indexed, after_event, Insert
from datetime import datetime, timezone
from pydantic import Field
from typing import Annotated

class Project(Document):
    created_at: datetime = datetime.now(timezone.utc)
    updated_at: datetime = datetime.now(timezone.utc)
    vector_collection_name: str | None = None
    
    class Settings:
        name = "projects" # MongoDB collection name

    @after_event(Insert)
    async def set_vector_collection_name(self):
        self.vector_collection_name = f"project_{self.id}_vector_collection"  
        await self.save()   
        