from decimal import Decimal

from pydantic import BaseModel


class RevenueChartPoint(BaseModel):
    label: str
    orders_count: int
    revenue: Decimal


class StatusChartPoint(BaseModel):
    status: str
    label: str
    count: int


class TopGameChartPoint(BaseModel):
    game_id: int
    title: str
    sales_count: int
    revenue: Decimal


class StatisticsRead(BaseModel):
    users_count: int
    games_count: int
    orders_count: int
    reviews_count: int
    pending_top_ups_count: int
    revenue_total: Decimal
    revenue_by_day: list[RevenueChartPoint]
    orders_by_status: list[StatusChartPoint]
    top_games: list[TopGameChartPoint]
