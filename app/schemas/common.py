from decimal import Decimal
from math import ceil

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str


class PaginationMeta(BaseModel):
    total: int
    page: int
    size: int
    pages: int

    @classmethod
    def create(cls, total: int, page: int, size: int) -> "PaginationMeta":
        return cls(total=total, page=page, size=size, pages=ceil(total / size) if total else 0)


def decimal_sum(values: list[Decimal]) -> Decimal:
    return sum(values, Decimal("0.00")).quantize(Decimal("0.01"))
