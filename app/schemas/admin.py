from decimal import Decimal

from pydantic import BaseModel


class StatisticsRead(BaseModel):
    users_count: int
    games_count: int
    orders_count: int
    reviews_count: int
    pending_top_ups_count: int
    revenue_total: Decimal
