from pydantic import BaseModel, Field

class ConversationMessageRequest(BaseModel):
    question: str = Field(min_length=1)
    limit: int = Field(default=10, ge=1, le=100)
    score_threshold: float | None = None