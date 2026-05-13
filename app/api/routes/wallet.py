from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.user import User
from app.models.wallet import TopUpRequest
from app.schemas.wallet import TopUpRequestCreate, TopUpRequestRead, TopUpRequestStatusUpdate
from app.services.wallet import WalletService


router = APIRouter(dependencies=[Depends(get_current_user)])
admin_router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/top-ups", response_model=list[TopUpRequestRead])
def list_top_ups(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[TopUpRequest]:
    return WalletService(db).list_for_user(current_user)


@router.post("/top-ups", response_model=TopUpRequestRead, status_code=status.HTTP_201_CREATED)
def create_top_up(
    payload: TopUpRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TopUpRequest:
    return WalletService(db).create_top_up_request(current_user, payload)


@admin_router.get("/top-ups", response_model=list[TopUpRequestRead])
def admin_list_top_ups(db: Session = Depends(get_db)) -> list[TopUpRequest]:
    return WalletService(db).list_all()


@admin_router.patch("/top-ups/{request_id}", response_model=TopUpRequestRead)
def admin_update_top_up(
    request_id: int,
    payload: TopUpRequestStatusUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> TopUpRequest:
    return WalletService(db).update_status(request_id, payload, current_user)
