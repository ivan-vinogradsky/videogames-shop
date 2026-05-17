from decimal import Decimal

from sqlalchemy.orm import Session

from app.exceptions.http import ConflictError, NotFoundError, PermissionDeniedError
from app.models.order import Order, OrderItem, OrderStatus
from app.models.user import User, UserRole
from app.repositories.cart import CartRepository
from app.repositories.order import OrderRepository
from app.repositories.user import UserRepository
from app.schemas.common import decimal_sum
from app.schemas.order import CheckoutRequest, OrderStatusUpdate


class OrderService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.orders = OrderRepository(db)
        self.cart = CartRepository(db)
        self.users = UserRepository(db)

    def list_for_user(self, user: User) -> list[Order]:
        return list(self.orders.list_for_user(user.id))

    def list_all(self) -> list[Order]:
        return list(self.orders.list_all())

    def get_order(self, user: User, order_id: int) -> Order:
        order = self.orders.get(order_id)
        if not order:
            raise NotFoundError("Заказ не найден")
        if user.role != UserRole.admin and order.user_id != user.id:
            raise PermissionDeniedError("Нет доступа к заказу")
        return order

    def checkout(self, user: User, payload: CheckoutRequest) -> Order:
        locked_user = self.users.get_by_id_for_update(user.id)
        if not locked_user or not locked_user.is_active:
            raise NotFoundError("User not found")

        cart_items = list(self.cart.list_for_user(locked_user.id))
        if not cart_items:
            raise NotFoundError("Корзина пуста")

        total = decimal_sum(
            [item.game.final_price * Decimal(item.quantity) for item in cart_items],
        )
        if Decimal(locked_user.balance or 0) < total:
            raise ConflictError("Недостаточно средств на балансе")

        order = Order(
            user_id=locked_user.id,
            status=OrderStatus.paid,
            total_amount=total,
            customer_name=payload.customer_name,
            customer_email=payload.customer_email,
            phone=payload.phone,
            address=payload.address,
            comment=payload.comment,
            items=[
                OrderItem(
                    game_id=item.game_id,
                    title_snapshot=item.game.title,
                    price=item.game.final_price,
                    quantity=item.quantity,
                )
                for item in cart_items
            ],
        )
        locked_user.balance = Decimal(locked_user.balance or 0) - total
        self.orders.add(order)
        self.cart.clear(locked_user.id)
        self.db.commit()
        self.db.refresh(order)
        return self.orders.get(order.id) or order

    def update_status(self, order_id: int, payload: OrderStatusUpdate) -> Order:
        order = self.orders.get_for_update(order_id)
        if not order:
            raise NotFoundError("Заказ не найден")

        locked_user = self.users.get_by_id_for_update(order.user_id)
        if not locked_user:
            raise NotFoundError("User not found")

        previous_status = order.status
        if previous_status != OrderStatus.cancelled and payload.status == OrderStatus.cancelled:
            locked_user.balance = Decimal(locked_user.balance or 0) + Decimal(order.total_amount)
        elif previous_status == OrderStatus.cancelled and payload.status != OrderStatus.cancelled:
            if Decimal(locked_user.balance or 0) < Decimal(order.total_amount):
                raise ConflictError("Недостаточно средств для повторного списания после отмены")
            locked_user.balance = Decimal(locked_user.balance or 0) - Decimal(order.total_amount)

        order.status = payload.status
        self.db.commit()
        self.db.refresh(order)
        return self.orders.get(order.id) or order
