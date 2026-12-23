
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict, field_validator


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    environment: str = "development"


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    environment: str | None = Field(default=None, max_length=30)

    # name and environment are NOT NULL in the database, so an explicit
    # null is rejected with 422. Leaving the field out is still allowed,
    # because validators don't run on default values.
    @field_validator("name", "environment")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class ProjectResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    environment: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
