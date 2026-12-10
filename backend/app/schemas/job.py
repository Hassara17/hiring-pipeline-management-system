
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    department: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=10)
    status: Literal["OPEN", "CLOSED"] = "OPEN"


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    department: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, min_length=10)
    status: Literal["OPEN", "CLOSED"] | None = None


class JobResponse(BaseModel):
    id: int
    title: str
    department: str
    description: str
    status: str
    is_archived: bool
    created_by: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
