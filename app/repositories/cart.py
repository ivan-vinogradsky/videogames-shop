from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.cart import CartItem
from app.models.game import Game


class CartRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_user(self, user_id: int) -> Sequence[CartItem]:
        return self.db.scalars(
            select(CartItem)
            .where(CartItem.user_id == user_id)
            .options(
                selectinload(CartItem.game).selectinload(Game.genres),
                selectinload(CartItem.game).selectinload(Game.platforms),
                selectinload(CartItem.game).selectinload(Game.screenshots),
                selectinload(CartItem.game).selectinload(Game.developer),
                selectinload(CartItem.game).selectinload(Game.publisher),
            )
            .order_by(CartItem.created_at.desc()),
        ).all()

    def get_item(self, user_id: int, game_id: int) -> CartItem | None:
        return self.db.scalar(
            select(CartItem).where(
                CartItem.user_id == user_id,
                CartItem.game_id == game_id,
            ),
        )

    def add(self, item: CartItem) -> CartItem:
        self.db.add(item)
        return item

    def delete(self, item: CartItem) -> None:
        self.db.delete(item)

    def clear(self, user_id: int) -> None:
        for item in self.list_for_user(user_id):
            self.db.delete(item)
