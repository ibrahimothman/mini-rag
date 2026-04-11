from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Annotated
from beanie import Document, Indexed, PydanticObjectId

class Conversation(Document):
    project_id: Annotated[PydanticObjectId, Indexed()]
    title: str | None = None # auto-generated from the first message
    created_at: datetime = datetime.now(timezone.utc)
    updated_at: datetime = datetime.now(timezone.utc)

    class Settings:
        name = "conversations"
