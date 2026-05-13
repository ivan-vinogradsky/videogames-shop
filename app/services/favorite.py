from __future__ import annotations

from sqlalchemy.orm import Session

from app.exceptions.http import NotFoundError
from app.models.favorite import Favorite
from app.models.user import User
from app.repositories.favorite import FavoriteRepository
from app.repositories.game import GameRepository


class FavoriteService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.favorites = FavoriteRepository(db)
        self.games = GameRepository(db)

    def list(self, user: User) -> list[Favorite]:
        return list(self.favorites.list_for_user(user.id))

    def add(self, user: User, game_id: int) -> list[Favorite]:
        game = self.games.get(game_id)
        if not game or not game.is_active:
            raise NotFoundError("Игра не найдена")
        if not self.favorites.get(user.id, game_id):
            self.favorites.add(Favorite(user_id=user.id, game_id=game_id))
            self.db.commit()
        return self.list(user)

    def remove(self, user: User, game_id: int) -> list[Favorite]:
        favorite = self.favorites.get(user.id, game_id)
        if not favorite:
            raise NotFoundError("Избранное не найдено")
        self.favorites.delete(favorite)
        self.db.commit()
        return self.list(user)
