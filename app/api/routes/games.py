from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import require_admin
from app.models.game import Game
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.game import GameCreate, GameListResponse, GameRead, GameUpdate
from app.services.game import GameService


public_router = APIRouter()
admin_router = APIRouter(dependencies=[Depends(require_admin)])


@public_router.get("", response_model=GameListResponse)
def list_games(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=12, ge=1, le=100),
    search: str | None = None,
    genre_id: int | None = None,
    platform_id: int | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    sort: str = "newest",
    db: Session = Depends(get_db),
) -> GameListResponse:
    return GameService(db).list_games(
        page=page,
        size=size,
        search=search,
        genre_id=genre_id,
        platform_id=platform_id,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
    )


@public_router.get("/{slug}", response_model=GameRead)
def get_game(slug: str, db: Session = Depends(get_db)) -> Game:
    return GameService(db).get_by_slug(slug)


@admin_router.get("", response_model=GameListResponse)
def admin_list_games(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=50, ge=1, le=100),
    search: str | None = None,
    sort: str = "newest",
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> GameListResponse:
    return GameService(db).list_games(
        page=page,
        size=size,
        search=search,
        genre_id=None,
        platform_id=None,
        min_price=None,
        max_price=None,
        sort=sort,
        active_only=False,
    )


@admin_router.get("/{game_id}", response_model=GameRead)
def admin_get_game(
    game_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Game:
    return GameService(db).get_by_id(game_id)


@admin_router.post("", response_model=GameRead, status_code=status.HTTP_201_CREATED)
def create_game(
    payload: GameCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Game:
    return GameService(db).create_game(payload)


@admin_router.patch("/{game_id}", response_model=GameRead)
def update_game(
    game_id: int,
    payload: GameUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Game:
    return GameService(db).update_game(game_id, payload)


@admin_router.delete("/{game_id}", response_model=MessageResponse)
def delete_game(
    game_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> MessageResponse:
    GameService(db).delete_game(game_id)
    return MessageResponse(message="Игра удалена")
