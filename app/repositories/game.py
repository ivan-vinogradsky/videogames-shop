from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, selectinload

from app.models.game import Game, GameScreenshot
from app.models.taxonomy import Developer, Genre, Platform, Publisher


class GameRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _with_relations(self, statement: Select[tuple[Game]]) -> Select[tuple[Game]]:
        return statement.options(
            selectinload(Game.genres),
            selectinload(Game.platforms),
            selectinload(Game.screenshots),
            selectinload(Game.developer),
            selectinload(Game.publisher),
        )

    def get(self, game_id: int) -> Game | None:
        return self.db.scalar(
            self._with_relations(select(Game).where(Game.id == game_id)),
        )

    def get_by_slug(self, slug: str, active_only: bool = True) -> Game | None:
        statement = select(Game).where(Game.slug == slug)
        if active_only:
            statement = statement.where(Game.is_active.is_(True))
        return self.db.scalar(self._with_relations(statement))

    def get_by_slug_any(self, slug: str) -> Game | None:
        return self.db.scalar(select(Game).where(Game.slug == slug))

    def list(
        self,
        *,
        page: int,
        size: int,
        search: str | None = None,
        genre_id: int | None = None,
        platform_id: int | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        sort: str = "newest",
        active_only: bool = True,
    ) -> tuple[Sequence[Game], int]:
        statement = select(Game)

        if active_only:
            statement = statement.where(Game.is_active.is_(True))
        if search:
            pattern = f"%{search.strip()}%"
            statement = statement.where(Game.title.ilike(pattern))
        if genre_id:
            statement = statement.join(Game.genres).where(Genre.id == genre_id)
        if platform_id:
            statement = statement.join(Game.platforms).where(Platform.id == platform_id)
        if min_price is not None:
            statement = statement.where(Game.price >= min_price)
        if max_price is not None:
            statement = statement.where(Game.price <= max_price)

        order_map = {
            "price_asc": Game.price.asc(),
            "price_desc": Game.price.desc(),
            "rating_desc": Game.rating.desc(),
            "title_asc": Game.title.asc(),
            "newest": Game.created_at.desc(),
        }
        count_statement = select(func.count()).select_from(
            statement.with_only_columns(Game.id).distinct().subquery(),
        )
        statement = statement.order_by(order_map.get(sort, Game.created_at.desc()))
        statement = statement.offset((page - 1) * size).limit(size)

        items = self.db.scalars(self._with_relations(statement).distinct()).unique().all()
        total = self.db.scalar(count_statement) or 0
        return items, total

    def add(self, game: Game) -> Game:
        self.db.add(game)
        return game

    def delete(self, game: Game) -> None:
        self.db.delete(game)

    def set_relations(
        self,
        game: Game,
        genres: list[Genre] | None,
        platforms: list[Platform] | None,
        developer: Developer | None,
        publisher: Publisher | None,
        screenshot_urls: list[str] | None,
    ) -> None:
        if genres is not None:
            game.genres = genres
        if platforms is not None:
            game.platforms = platforms
        if developer is not None:
            game.developer = developer
        if publisher is not None:
            game.publisher = publisher
        if screenshot_urls is not None:
            game.screenshots = [
                GameScreenshot(url=url, sort_order=index)
                for index, url in enumerate(screenshot_urls)
            ]
