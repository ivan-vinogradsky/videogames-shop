from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel
from app.schemas.game import GameRead


class CartItemCreate(BaseModel):
    game_id: int
    quantity: int = Field(default=1, ge=1, le=10)


class CartItemRead(ORMModel):
    id: int
    game: GameRead
    quantity: int
    created_at: datetime
    subtotal: Decimal


class CartRead(BaseModel):
    items: list[CartItemRead]
    total: Decimal
