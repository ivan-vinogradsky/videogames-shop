from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.order import OrderStatus
from app.repositories.game import GameRepository
from app.repositories.order import OrderRepository
from app.repositories.review import ReviewRepository
from app.repositories.user import UserRepository
from app.repositories.wallet import TopUpRequestRepository
from app.schemas.admin import RevenueChartPoint, StatisticsRead, StatusChartPoint, TopGameChartPoint


ORDER_STATUS_LABELS = {
    OrderStatus.pending: "Ожидает оплаты",
    OrderStatus.paid: "Оплачен",
    OrderStatus.completed: "Завершён",
    OrderStatus.cancelled: "Отменён",
}
ORDER_STATUS_LABELS_BY_VALUE = {status.value: label for status, label in ORDER_STATUS_LABELS.items()}


def order_status_value(status: OrderStatus | str) -> str:
    return getattr(status, "value", str(status))


def order_status_label(status: OrderStatus | str) -> str:
    raw_value = order_status_value(status)
    enum_value = status if isinstance(status, OrderStatus) else None
    return ORDER_STATUS_LABELS.get(enum_value, ORDER_STATUS_LABELS_BY_VALUE.get(raw_value, raw_value))


class AdminService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)
        self.games = GameRepository(db)
        self.orders = OrderRepository(db)
        self.reviews = ReviewRepository(db)
        self.top_ups = TopUpRequestRepository(db)

    def statistics(self) -> StatisticsRead:
        _, games_count = self.games.list(page=1, size=1, active_only=False)
        revenue = self.orders.revenue()
        return StatisticsRead(
            users_count=self.users.count(),
            games_count=games_count,
            orders_count=self.orders.count(),
            reviews_count=self.reviews.count(),
            pending_top_ups_count=self.top_ups.pending_count(),
            revenue_total=Decimal(revenue).quantize(Decimal("0.01")),
            revenue_by_day=[
                RevenueChartPoint(
                    label=str(day),
                    orders_count=orders_count,
                    revenue=Decimal(revenue).quantize(Decimal("0.01")),
                )
                for day, orders_count, revenue in reversed(self.orders.revenue_by_day(days=14))
            ],
            orders_by_status=[
                StatusChartPoint(
                    status=order_status_value(status),
                    label=order_status_label(status),
                    count=count,
                )
                for status, count in self.orders.count_by_status()
            ],
            top_games=[
                TopGameChartPoint(
                    game_id=game_id,
                    title=title,
                    sales_count=sales_count,
                    revenue=Decimal(revenue).quantize(Decimal("0.01")),
                )
                for game_id, title, sales_count, revenue in self.orders.top_games(limit=5)
            ],
        )
