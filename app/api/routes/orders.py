from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.order import Order
from app.models.user import User
from app.schemas.order import CheckoutRequest, OrderRead, OrderStatusUpdate
from app.services.order import OrderService


router = APIRouter(dependencies=[Depends(get_current_user)])
admin_router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("", response_model=list[OrderRead])
def list_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Order]:
    return OrderService(db).list_for_user(current_user)


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def checkout(
    payload: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Order:
    return OrderService(db).checkout(current_user, payload)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Order:
    return OrderService(db).get_order(current_user, order_id)


@admin_router.get("", response_model=list[OrderRead])
def admin_list_orders(db: Session = Depends(get_db)) -> list[Order]:
    return OrderService(db).list_all()


@admin_router.patch("/{order_id}/status", response_model=OrderRead)
def admin_update_status(
    order_id: int,
    payload: OrderStatusUpdate,
    db: Session = Depends(get_db),
) -> Order:
    return OrderService(db).update_status(order_id, payload)
