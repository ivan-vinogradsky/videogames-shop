from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import decode_token
from app.db.session import get_db
from app.exceptions.http import AuthenticationError, PermissionDeniedError
from app.models.user import User, UserRole
from app.repositories.user import UserRepository


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    settings = get_settings()
    token = request.cookies.get(settings.auth_access_cookie_name)
    if not token:
        raise AuthenticationError("Требуется авторизация")

    payload = decode_token(token)
    if not payload or payload.get("typ") != "access":
        raise AuthenticationError("Требуется авторизация")

    user = UserRepository(db).get_by_id(int(payload["sub"]))
    if not user or not user.is_active:
        raise AuthenticationError("Пользователь не найден или отключен")
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.admin:
        raise PermissionDeniedError("Требуются права администратора")
    return current_user
