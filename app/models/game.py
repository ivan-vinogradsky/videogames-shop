from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Table,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


game_genres = Table(
    "game_genres",
    Base.metadata,
    Column("game_id", ForeignKey("games.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "genre_id",
        ForeignKey("genres.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)

game_platforms = Table(
    "game_platforms",
    Base.metadata,
    Column("game_id", ForeignKey("games.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "platform_id",
        ForeignKey("platforms.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Game(Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(220), index=True)
    slug: Mapped[str] = mapped_column(String(240), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text)
    short_description: Mapped[str] = mapped_column(String(500))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    discount_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cover_url: Mapped[str | None] = mapped_column(String(600))
    release_date: Mapped[date | None] = mapped_column(Date)
    developer_id: Mapped[int | None] = mapped_column(ForeignKey("developers.id"))
    publisher_id: Mapped[int | None] = mapped_column(ForeignKey("publishers.id"))
    rating: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    developer = relationship("Developer", back_populates="games")
    publisher = relationship("Publisher", back_populates="games")
    genres = relationship(
        "Genre",
        secondary=game_genres,
        back_populates="games",
    )
    platforms = relationship(
        "Platform",
        secondary=game_platforms,
        back_populates="games",
    )
    screenshots = relationship(
        "GameScreenshot",
        back_populates="game",
        cascade="all, delete-orphan",
        order_by="GameScreenshot.sort_order",
    )
    reviews = relationship("Review", back_populates="game", cascade="all, delete-orphan")
    cart_items = relationship("CartItem", back_populates="game")
    favorites = relationship("Favorite", back_populates="game")
    order_items = relationship("OrderItem", back_populates="game")

    @property
    def final_price(self) -> Decimal:
        if not self.discount_percent:
            return self.price
        discount = Decimal(100 - self.discount_percent) / Decimal(100)
        return (self.price * discount).quantize(Decimal("0.01"))

    def __str__(self) -> str:
        return self.title


class GameScreenshot(Base):
    __tablename__ = "game_screenshots"

    id: Mapped[int] = mapped_column(primary_key=True)
    game_id: Mapped[int] = mapped_column(
        ForeignKey("games.id", ondelete="CASCADE"),
        index=True,
    )
    url: Mapped[str] = mapped_column(String(600))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    game = relationship("Game", back_populates="screenshots")

    def __str__(self) -> str:
        return f"{self.game_id}: screenshot #{self.sort_order}"
