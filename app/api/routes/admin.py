from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import require_admin
from app.models.user import User
from app.schemas.admin import StatisticsRead
from app.schemas.common import MessageResponse
from app.schemas.user import AdminUserUpdate, UserRead
from app.services.admin import AdminService
from app.services.user import UserService


router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/statistics", response_model=StatisticsRead)
def statistics(db: Session = Depends(get_db)) -> StatisticsRead:
    return AdminService(db).statistics()


@router.get("/users", response_model=list[UserRead])
def list_users(db: Session = Depends(get_db)) -> list[User]:
    return UserService(db).list_users()


@router.patch("/users/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    payload: AdminUserUpdate,
    db: Session = Depends(get_db),
) -> User:
    return UserService(db).admin_update_user(user_id, payload)


@router.delete("/users/{user_id}", response_model=MessageResponse)
def deactivate_user(user_id: int, db: Session = Depends(get_db)) -> MessageResponse:
    UserService(db).deactivate_user(user_id)
    return MessageResponse(message="Пользователь отключен")
