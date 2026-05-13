from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.cookies import clear_auth_cookies, set_auth_cookies
from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.exceptions.http import AuthenticationError
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.user import UserCreate, UserLogin, UserRead
from app.services.auth import AuthService


router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    return AuthService(db).register(payload)


@router.post("/login", response_model=MessageResponse)
def login(
    payload: UserLogin,
    response: Response,
    db: Session = Depends(get_db),
) -> MessageResponse:
    tokens = AuthService(db).login(payload)
    set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
    return MessageResponse(message="Вход выполнен")


@router.post("/refresh", response_model=MessageResponse)
def refresh(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> MessageResponse:
    settings = get_settings()
    refresh_token = request.cookies.get(settings.auth_refresh_cookie_name)
    if not refresh_token:
        raise AuthenticationError("Требуется refresh token")
    tokens = AuthService(db).refresh(refresh_token)
    set_auth_cookies(response, tokens.access_token, tokens.refresh_token)
    return MessageResponse(message="Сессия обновлена")


@router.get("/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post("/logout", response_model=MessageResponse)
def logout(response: Response) -> MessageResponse:
    clear_auth_cookies(response)
    return MessageResponse(message="Выход выполнен")
