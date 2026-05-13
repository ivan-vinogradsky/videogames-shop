from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories.game import GameRepository
from app.repositories.order import OrderRepository
from app.repositories.review import ReviewRepository
from app.repositories.user import UserRepository
from app.repositories.wallet import TopUpRequestRepository
from app.schemas.admin import StatisticsRead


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
        )
