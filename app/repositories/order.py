from collections.abc import Sequence
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.game import Game
from app.models.order import Order, OrderItem, OrderStatus


class OrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, order_id: int) -> Order | None:
        return self.db.scalar(
            select(Order)
            .where(Order.id == order_id)
            .options(selectinload(Order.items), selectinload(Order.user)),
        )

    def get_for_update(self, order_id: int) -> Order | None:
        return self.db.scalar(
            select(Order)
            .where(Order.id == order_id)
            .options(selectinload(Order.items), selectinload(Order.user))
            .with_for_update()
            .execution_options(populate_existing=True),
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
        return self.db.scalar(
            select(func.coalesce(func.sum(Order.total_amount), 0)).where(Order.status != OrderStatus.cancelled),
        ) or Decimal("0")

    def user_has_paid_game(self, user_id: int, game_id: int) -> bool:
        return bool(
            self.db.scalar(
                select(OrderItem.id)
                .join(Order)
                .where(
                    Order.user_id == user_id,
                    Order.status.in_([OrderStatus.paid, OrderStatus.completed]),
                    OrderItem.game_id == game_id,
                )
                .limit(1),
            ),
        )

    def revenue_by_day(self, days: int = 14) -> Sequence[tuple[str, int, Decimal]]:
        day_expr = func.date(Order.created_at)
        return self.db.execute(
            select(
                day_expr.label("day"),
                func.count(Order.id).label("orders_count"),
                func.coalesce(func.sum(Order.total_amount), 0).label("revenue"),
            )
            .where(Order.status != OrderStatus.cancelled)
            .group_by(day_expr)
            .order_by(day_expr.desc())
            .limit(days),
        ).all()

    def count_by_status(self) -> Sequence[tuple[OrderStatus, int]]:
        return self.db.execute(
            select(Order.status, func.count(Order.id))
            .group_by(Order.status)
            .order_by(func.count(Order.id).desc()),
        ).all()

    def top_games(self, limit: int = 5) -> Sequence[tuple[int, str, int, Decimal]]:
        return self.db.execute(
            select(
                OrderItem.game_id,
                func.coalesce(Game.title, func.max(OrderItem.title_snapshot)).label("title"),
                func.coalesce(func.sum(OrderItem.quantity), 0).label("sales_count"),
                func.coalesce(func.sum(OrderItem.price * OrderItem.quantity), 0).label("revenue"),
            )
            .join(Order)
            .outerjoin(Game, Game.id == OrderItem.game_id)
            .where(Order.status != OrderStatus.cancelled, OrderItem.game_id.is_not(None))
            .group_by(OrderItem.game_id, Game.title)
            .order_by(func.sum(OrderItem.quantity).desc())
            .limit(limit),
        ).all()

    def add(self, order: Order) -> Order:
        self.db.add(order)
        return order
