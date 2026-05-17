from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.review import Review
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.review import ReviewCreate, ReviewEligibilityRead, ReviewRead, ReviewUpdate
from app.services.review import ReviewService


router = APIRouter()
admin_router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/games/{game_id}/reviews", response_model=list[ReviewRead])
def list_reviews(game_id: int, db: Session = Depends(get_db)) -> list[Review]:
    return ReviewService(db).list_for_game(game_id)


@router.get("/games/{game_id}/reviews/eligibility", response_model=ReviewEligibilityRead)
def review_eligibility(
    game_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReviewEligibilityRead:
    return ReviewService(db).eligibility(current_user, game_id)


@router.post(
    "/games/{game_id}/reviews",
    response_model=ReviewRead,
    status_code=status.HTTP_201_CREATED,
)
def create_review(
    game_id: int,
    payload: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Review:
    return ReviewService(db).create(current_user, game_id, payload)


@router.patch("/reviews/{review_id}", response_model=ReviewRead)
def update_review(
    review_id: int,
    payload: ReviewUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Review:
    return ReviewService(db).update(current_user, review_id, payload)


@router.delete("/reviews/{review_id}", response_model=MessageResponse)
def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    ReviewService(db).delete(current_user, review_id)
    return MessageResponse(message="Отзыв удален")


@admin_router.get("", response_model=list[ReviewRead])
def admin_list_reviews(db: Session = Depends(get_db)) -> list[Review]:
    return ReviewService(db).list_all()


@admin_router.patch("/{review_id}", response_model=ReviewRead)
def admin_update_review(
    review_id: int,
    payload: ReviewUpdate,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Review:
    return ReviewService(db).update(admin_user, review_id, payload)


@admin_router.delete("/{review_id}", response_model=MessageResponse)
def admin_delete_review(
    review_id: int,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> MessageResponse:
    ReviewService(db).delete(admin_user, review_id, admin_mode=True)
    return MessageResponse(message="Отзыв удален администратором")
