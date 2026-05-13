from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import require_admin
from app.models.taxonomy import Genre
from app.schemas.common import MessageResponse
from app.schemas.taxonomy import TaxonomyCreate, TaxonomyRead, TaxonomyUpdate
from app.services.taxonomy import TaxonomyService


public_router = APIRouter()
admin_router = APIRouter(dependencies=[Depends(require_admin)])


@public_router.get("", response_model=list[TaxonomyRead])
def list_genres(db: Session = Depends(get_db)) -> list[Genre]:
    return TaxonomyService(db, Genre).list()


@admin_router.post("", response_model=TaxonomyRead, status_code=status.HTTP_201_CREATED)
def create_genre(payload: TaxonomyCreate, db: Session = Depends(get_db)) -> Genre:
    return TaxonomyService(db, Genre).create(payload)


@admin_router.patch("/{genre_id}", response_model=TaxonomyRead)
def update_genre(
    genre_id: int,
    payload: TaxonomyUpdate,
    db: Session = Depends(get_db),
) -> Genre:
    return TaxonomyService(db, Genre).update(genre_id, payload)


@admin_router.delete("/{genre_id}", response_model=MessageResponse)
def delete_genre(genre_id: int, db: Session = Depends(get_db)) -> MessageResponse:
    TaxonomyService(db, Genre).delete(genre_id)
    return MessageResponse(message="Жанр удален")
