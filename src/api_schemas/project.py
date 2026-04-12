from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class ProjectCreateRequest(BaseModel):
    project_id: str = Field(min_length=1)
    

class ProjectFilterRequest(BaseModel):
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    # more filters can be added here

class ProjectResponse(BaseModel):
    id: str
    created_at: datetime
    updated_at: datetime
    vector_collection_name: str | None = None


