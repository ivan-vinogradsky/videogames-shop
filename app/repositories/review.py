from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.review import Review


class ReviewRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, review_id: int) -> Review | None:
        return self.db.scalar(
            select(Review)
            .where(Review.id == review_id)
            .options(selectinload(Review.user)),
        )

    def get_for_user_game(self, user_id: int, game_id: int) -> Review | None:
        return self.db.scalar(
            select(Review).where(Review.user_id == user_id, Review.game_id == game_id),
        )

    def list_for_game(self, game_id: int, approved_only: bool = True) -> Sequence[Review]:
        statement = (
            select(Review)
            .where(Review.game_id == game_id)
            .options(selectinload(Review.user))
            .order_by(Review.created_at.desc())
        )
        if approved_only:
            statement = statement.where(Review.is_approved.is_(True))
        return self.db.scalars(statement).all()

    def list_all(self) -> Sequence[Review]:
        return self.db.scalars(
            select(Review)
            .options(selectinload(Review.user))
            .order_by(Review.created_at.desc()),
        ).all()

    def count(self) -> int:
        return self.db.scalar(select(func.count(Review.id))) or 0

    def count_for_game(self, game_id: int) -> int:
        return self.db.scalar(select(func.count(Review.id)).where(Review.game_id == game_id)) or 0

    def average_for_game(self, game_id: int) -> float:
        return self.db.scalar(
            select(func.coalesce(func.avg(Review.rating), 0)).where(
                Review.game_id == game_id,
                Review.is_approved.is_(True),
            ),
        ) or 0

    def add(self, review: Review) -> Review:
        self.db.add(review)
        return review

    def delete(self, review: Review) -> None:
        self.db.delete(review)
