
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict, field_validator


ProjectEnvironment = Literal["development", "staging", "production"]


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    environment: ProjectEnvironment = "development"


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    environment: ProjectEnvironment | None = None

    # name and environment are NOT NULL in the database, so an explicit
    # null is rejected with 422. Leaving the field out is still allowed,
    # because validators don't run on default values.
    @field_validator("name", "environment")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class ProjectReplace(BaseModel):
    # PUT replaces the whole project, so every field is required.
    # description may be null, but it must be sent.
    name: str = Field(min_length=2, max_length=150)
    description: str | None
    environment: ProjectEnvironment


class ProjectResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    environment: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
