from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

VALID_STATUSES = ("want", "reading", "done")


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    status: str = "want"
    rating: Optional[float] = Field(None, ge=0, le=5)


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    author: Optional[str] = Field(None, min_length=1, max_length=100)
    status: Optional[str] = None
    rating: Optional[float] = Field(None, ge=0, le=5)


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    status: str
    rating: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


class StatsOut(BaseModel):
    total: int
    by_status: dict[str, int]
    average_rating: Optional[float]
    rated_count: int
