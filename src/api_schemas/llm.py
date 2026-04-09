from pydantic import BaseModel, Field
from store.llm.enum import InputType

class QuestionRequest(BaseModel):
    question: str = Field(min_length=1)

class EmbedRequest(BaseModel):
    input: str = Field(min_length=1)
    input_type: InputType = Field(default=InputType.QUERY)