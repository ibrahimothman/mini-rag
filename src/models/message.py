from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Annotated
from beanie import Document, Indexed, PydanticObjectId

class Message(Document):
    conversation_id: Annotated[PydanticObjectId, Indexed()]
    role: str
    content: str
    source: list[dict] | None = None
    created_at: datetime = datetime.now(timezone.utc)


    class Settings:
        name = "messages"