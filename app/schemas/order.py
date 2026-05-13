from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field

from app.models.order import OrderStatus
from app.schemas.common import ORMModel


class CheckoutRequest(BaseModel):
    customer_name: str = Field(min_length=2, max_length=160)
    customer_email: EmailStr
    phone: str | None = Field(default=None, max_length=50)
    address: str | None = Field(default=None, max_length=500)
    comment: str | None = Field(default=None, max_length=1000)


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderItemRead(ORMModel):
    id: int
    game_id: int | None
    title_snapshot: str
    price: Decimal
    quantity: int


class OrderRead(ORMModel):
    id: int
    user_id: int
    status: OrderStatus
    total_amount: Decimal
    customer_name: str
    customer_email: EmailStr
    phone: str | None
    address: str | None
    comment: str | None
    items: list[OrderItemRead] = []
    created_at: datetime
    updated_at: datetime
