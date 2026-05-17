from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class ReviewUserRead(ORMModel):
    id: int
    username: str


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    text: str = Field(min_length=5, max_length=3000)


class ReviewUpdate(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    text: str | None = Field(default=None, min_length=5, max_length=3000)
    is_approved: bool | None = None


class ReviewRead(ORMModel):
    id: int
    user_id: int
    game_id: int
    user: ReviewUserRead
    rating: int
    text: str
    is_approved: bool
    created_at: datetime
    updated_at: datetime


class ReviewEligibilityRead(BaseModel):
    can_review: bool
    has_review: bool
    has_purchased: bool
    message: str
