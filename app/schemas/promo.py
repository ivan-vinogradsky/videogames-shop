from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel


class PromoCodeRedeemRequest(BaseModel):
    code: str = Field(min_length=3, max_length=60)

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        return value.strip().upper()


class PromoCodeRead(ORMModel):
    id: int
    code: str
    description: str | None
    amount: Decimal
    usage_limit: int | None
    used_count: int
    is_active: bool
    starts_at: datetime | None
    ends_at: datetime | None
    created_at: datetime
    updated_at: datetime


class PromoCodeRedemptionRead(ORMModel):
    id: int
    promo_code_id: int
    amount: Decimal
    created_at: datetime
    promo_code: PromoCodeRead | None = None


class PromoCodeRedeemResponse(BaseModel):
    message: str
    amount: Decimal
    balance: Decimal
    promo_code: str
