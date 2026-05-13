from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.models.favorite import Favorite
from app.models.user import User
from app.schemas.favorite import FavoriteRead
from app.services.favorite import FavoriteService


router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[FavoriteRead])
def list_favorites(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Favorite]:
    return FavoriteService(db).list(current_user)


@router.post("/{game_id}", response_model=list[FavoriteRead])
def add_favorite(
    game_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Favorite]:
    return FavoriteService(db).add(current_user, game_id)


@router.delete("/{game_id}", response_model=list[FavoriteRead])
def remove_favorite(
    game_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Favorite]:
    return FavoriteService(db).remove(current_user, game_id)
