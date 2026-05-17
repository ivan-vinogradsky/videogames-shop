from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Genre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    slug: Mapped[str] = mapped_column(String(140), unique=True, index=True)

    games = relationship(
        "Game",
        secondary="game_genres",
        back_populates="genres",
    )

    def __str__(self) -> str:
        return self.name


class Platform(Base):
    __tablename__ = "platforms"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    slug: Mapped[str] = mapped_column(String(140), unique=True, index=True)

    games = relationship(
        "Game",
        secondary="game_platforms",
        back_populates="platforms",
    )

    def __str__(self) -> str:
        return self.name


class Publisher(Base):
    __tablename__ = "publishers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), unique=True, index=True)

    games = relationship("Game", back_populates="publisher")

    def __str__(self) -> str:
        return self.name


class Developer(Base):
    __tablename__ = "developers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), unique=True, index=True)

    games = relationship("Game", back_populates="developer")

    def __str__(self) -> str:
        return self.name
