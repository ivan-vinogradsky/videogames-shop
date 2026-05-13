from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.cart import CartItemCreate, CartRead
from app.services.cart import CartService


router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("", response_model=CartRead)
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartRead:
    return CartService(db).get_cart(current_user)


@router.post("/items", response_model=CartRead)
def add_item(
    payload: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartRead:
    return CartService(db).add_item(current_user, payload)


@router.delete("/items/{game_id}", response_model=CartRead)
def remove_item(
    game_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartRead:
    return CartService(db).remove_item(current_user, game_id)


@router.delete("", response_model=CartRead)
def clear_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartRead:
    return CartService(db).clear(current_user)
