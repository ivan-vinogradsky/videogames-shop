from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import require_admin
from app.models.taxonomy import Platform
from app.schemas.common import MessageResponse
from app.schemas.taxonomy import TaxonomyCreate, TaxonomyRead, TaxonomyUpdate
from app.services.taxonomy import TaxonomyService


public_router = APIRouter()
admin_router = APIRouter(dependencies=[Depends(require_admin)])


@public_router.get("", response_model=list[TaxonomyRead])
def list_platforms(db: Session = Depends(get_db)) -> list[Platform]:
    return TaxonomyService(db, Platform).list()


@admin_router.post("", response_model=TaxonomyRead, status_code=status.HTTP_201_CREATED)
def create_platform(payload: TaxonomyCreate, db: Session = Depends(get_db)) -> Platform:
    return TaxonomyService(db, Platform).create(payload)


@admin_router.patch("/{platform_id}", response_model=TaxonomyRead)
def update_platform(
    platform_id: int,
    payload: TaxonomyUpdate,
    db: Session = Depends(get_db),
) -> Platform:
    return TaxonomyService(db, Platform).update(platform_id, payload)


@admin_router.delete("/{platform_id}", response_model=MessageResponse)
def delete_platform(platform_id: int, db: Session = Depends(get_db)) -> MessageResponse:
    TaxonomyService(db, Platform).delete(platform_id)
    return MessageResponse(message="Платформа удалена")
