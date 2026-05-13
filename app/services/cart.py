from decimal import Decimal

from sqlalchemy.orm import Session

from app.exceptions.http import NotFoundError, ValidationAppError
from app.models.cart import CartItem
from app.models.user import User
from app.repositories.cart import CartRepository
from app.repositories.game import GameRepository
from app.schemas.cart import CartItemCreate, CartRead
from app.schemas.common import decimal_sum


class CartService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.cart = CartRepository(db)
        self.games = GameRepository(db)

    def get_cart(self, user: User) -> CartRead:
        items = list(self.cart.list_for_user(user.id))
        total = decimal_sum([item.game.final_price * item.quantity for item in items])
        return CartRead(items=items, total=total)

    def add_item(self, user: User, payload: CartItemCreate) -> CartRead:
        game = self.games.get(payload.game_id)
        if not game or not game.is_active:
            raise NotFoundError("Игра не найдена")
        item = self.cart.get_item(user.id, payload.game_id)
        if item:
            item.quantity = min(item.quantity + payload.quantity, 10)
        else:
            item = CartItem(
                user_id=user.id,
                game_id=payload.game_id,
                quantity=payload.quantity,
            )
            self.cart.add(item)
        self.db.commit()
        return self.get_cart(user)

    def remove_item(self, user: User, game_id: int) -> CartRead:
        item = self.cart.get_item(user.id, game_id)
        if not item:
            raise NotFoundError("Позиция корзины не найдена")
        self.cart.delete(item)
        self.db.commit()
        return self.get_cart(user)

    def clear(self, user: User) -> CartRead:
        self.cart.clear(user.id)
        self.db.commit()
        return CartRead(items=[], total=Decimal("0.00"))

    def ensure_not_empty(self, user: User) -> list[CartItem]:
        items = list(self.cart.list_for_user(user.id))
        if not items:
            raise ValidationAppError("Корзина пуста")
        return items
