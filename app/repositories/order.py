from collections.abc import Sequence
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.order import Order


class OrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, order_id: int) -> Order | None:
        return self.db.scalar(
            select(Order)
            .where(Order.id == order_id)
            .options(selectinload(Order.items)),
        )

    def list_for_user(self, user_id: int) -> Sequence[Order]:
        return self.db.scalars(
            select(Order)
            .where(Order.user_id == user_id)
            .options(selectinload(Order.items))
            .order_by(Order.created_at.desc()),
        ).all()

    def list_all(self) -> Sequence[Order]:
        return self.db.scalars(
            select(Order).options(selectinload(Order.items)).order_by(Order.created_at.desc()),
        ).all()

    def count(self) -> int:
        return self.db.scalar(select(func.count(Order.id))) or 0

    def revenue(self) -> Decimal:
        return self.db.scalar(select(func.coalesce(func.sum(Order.total_amount), 0))) or Decimal("0")

    def add(self, order: Order) -> Order:
        self.db.add(order)
        return order
