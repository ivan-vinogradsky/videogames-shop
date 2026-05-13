from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel, PaginationMeta
from app.schemas.taxonomy import CompanyRead, TaxonomyRead


class GameScreenshotRead(ORMModel):
    id: int
    url: str
    sort_order: int


class GameBase(BaseModel):
    title: str = Field(min_length=2, max_length=220)
    slug: str | None = Field(default=None, max_length=240)
    description: str = Field(min_length=10)
    short_description: str = Field(min_length=5, max_length=500)
    price: Decimal = Field(ge=0)
    discount_percent: int = Field(default=0, ge=0, le=95)
    cover_url: str | None = Field(default=None, max_length=600)
    release_date: date | None = None
    developer_name: str | None = Field(default=None, max_length=160)
    publisher_name: str | None = Field(default=None, max_length=160)
    genre_ids: list[int] = Field(default_factory=list)
    platform_ids: list[int] = Field(default_factory=list)
    screenshot_urls: list[str] = Field(default_factory=list)
    is_active: bool = True

    @field_validator("screenshot_urls")
    @classmethod
    def clean_screenshot_urls(cls, value: list[str]) -> list[str]:
        return [item.strip() for item in value if item.strip()]


class GameCreate(GameBase):
    pass


class GameUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=220)
    slug: str | None = Field(default=None, max_length=240)
    description: str | None = Field(default=None, min_length=10)
    short_description: str | None = Field(default=None, min_length=5, max_length=500)
    price: Decimal | None = Field(default=None, ge=0)
    discount_percent: int | None = Field(default=None, ge=0, le=95)
    cover_url: str | None = Field(default=None, max_length=600)
    release_date: date | None = None
    developer_name: str | None = Field(default=None, max_length=160)
    publisher_name: str | None = Field(default=None, max_length=160)
    genre_ids: list[int] | None = None
    platform_ids: list[int] | None = None
    screenshot_urls: list[str] | None = None
    is_active: bool | None = None


class GameRead(ORMModel):
    id: int
    title: str
    slug: str
    description: str
    short_description: str
    price: Decimal
    discount_percent: int
    final_price: Decimal
    cover_url: str | None
    release_date: date | None
    developer: CompanyRead | None
    publisher: CompanyRead | None
    rating: Decimal
    is_active: bool
    genres: list[TaxonomyRead] = Field(default_factory=list)
    platforms: list[TaxonomyRead] = Field(default_factory=list)
    screenshots: list[GameScreenshotRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class GameListResponse(BaseModel):
    items: list[GameRead]
    meta: PaginationMeta
