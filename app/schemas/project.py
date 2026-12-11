
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    environment: str = "development"


class ProjectResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    environment: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
