from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.favorite import Favorite
from app.models.game import Game


class FavoriteRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_user(self, user_id: int) -> Sequence[Favorite]:
        return self.db.scalars(
            select(Favorite)
            .where(Favorite.user_id == user_id)
            .options(
                selectinload(Favorite.game).selectinload(Game.genres),
                selectinload(Favorite.game).selectinload(Game.platforms),
                selectinload(Favorite.game).selectinload(Game.screenshots),
                selectinload(Favorite.game).selectinload(Game.developer),
                selectinload(Favorite.game).selectinload(Game.publisher),
            )
            .order_by(Favorite.created_at.desc()),
        ).all()

    def get(self, user_id: int, game_id: int) -> Favorite | None:
        return self.db.scalar(
            select(Favorite).where(
                Favorite.user_id == user_id,
                Favorite.game_id == game_id,
            ),
        )

    def add(self, favorite: Favorite) -> Favorite:
        self.db.add(favorite)
        return favorite

    def delete(self, favorite: Favorite) -> None:
        self.db.delete(favorite)
