from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.wallet import TopUpStatus
from app.schemas.common import ORMModel


class TopUpUserRead(ORMModel):
    id: int
    email: str
    username: str
    balance: Decimal


class TopUpRequestCreate(BaseModel):
    amount: Decimal = Field(gt=0, le=100000)
    comment: str | None = Field(default=None, max_length=1000)


class TopUpRequestStatusUpdate(BaseModel):
    status: TopUpStatus
    admin_comment: str | None = Field(default=None, max_length=1000)


class TopUpRequestRead(ORMModel):
    id: int
    user_id: int
    amount: Decimal
    status: TopUpStatus
    comment: str | None
    admin_comment: str | None
    reviewed_by_id: int | None
    reviewed_at: datetime | None
    created_at: datetime
    updated_at: datetime
    user: TopUpUserRead | None = None
