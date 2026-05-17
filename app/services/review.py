from sqlalchemy.orm import Session

from app.exceptions.http import ConflictError, NotFoundError, PermissionDeniedError
from app.models.review import Review
from app.models.user import User, UserRole
from app.repositories.game import GameRepository
from app.repositories.order import OrderRepository
from app.repositories.review import ReviewRepository
from app.schemas.review import ReviewCreate, ReviewEligibilityRead, ReviewUpdate
from app.services.game import GameService


class ReviewService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.reviews = ReviewRepository(db)
        self.games = GameRepository(db)
        self.orders = OrderRepository(db)

    def list_for_game(self, game_id: int) -> list[Review]:
        if not self.games.get(game_id):
            raise NotFoundError("Игра не найдена")
        return list(self.reviews.list_for_game(game_id))

    def list_all(self) -> list[Review]:
        return list(self.reviews.list_all())

    def eligibility(self, user: User, game_id: int) -> ReviewEligibilityRead:
        game = self.games.get(game_id)
        if not game or not game.is_active:
            raise NotFoundError("Игра не найдена")

        has_review = bool(self.reviews.get_for_user_game(user.id, game_id))
        has_purchased = self.orders.user_has_paid_game(user.id, game_id)
        can_review = has_review or has_purchased

        if has_review:
            message = "Вы уже оставили отзыв и можете его редактировать"
        elif has_purchased:
            message = "Покупка подтверждена, отзыв доступен"
        else:
            message = "Отзыв можно оставить только после покупки игры"

        return ReviewEligibilityRead(
            can_review=can_review,
            has_review=has_review,
            has_purchased=has_purchased,
            message=message,
        )

    def create(self, user: User, game_id: int, payload: ReviewCreate) -> Review:
        game = self.games.get(game_id)
        if not game or not game.is_active:
            raise NotFoundError("Игра не найдена")
        if not self.orders.user_has_paid_game(user.id, game_id):
            raise PermissionDeniedError("Отзыв можно оставить только после покупки игры")
        if self.reviews.get_for_user_game(user.id, game_id):
            raise ConflictError("Вы уже оставили отзыв на эту игру")
        review = Review(
            user_id=user.id,
            game_id=game_id,
            rating=payload.rating,
            text=payload.text,
        )
        self.reviews.add(review)
        self.db.flush()
        GameService(self.db).recalculate_rating(game_id)
        self.db.commit()
        self.db.refresh(review)
        return self.reviews.get(review.id) or review

    def update(self, user: User, review_id: int, payload: ReviewUpdate) -> Review:
        review = self.reviews.get(review_id)
        if not review:
            raise NotFoundError("Отзыв не найден")
        if user.role != UserRole.admin and review.user_id != user.id:
            raise PermissionDeniedError("Нельзя редактировать чужой отзыв")

        data = payload.model_dump(exclude_unset=True)
        if "rating" in data:
            review.rating = data["rating"]
        if "text" in data:
            review.text = data["text"]
        if user.role == UserRole.admin and "is_approved" in data:
            review.is_approved = data["is_approved"]
        self.db.flush()
        GameService(self.db).recalculate_rating(review.game_id)
        self.db.commit()
        self.db.refresh(review)
        return self.reviews.get(review.id) or review

    def delete(self, user: User, review_id: int, admin_mode: bool = False) -> None:
        review = self.reviews.get(review_id)
        if not review:
            raise NotFoundError("Отзыв не найден")
        if not admin_mode and review.user_id != user.id:
            raise PermissionDeniedError("Нельзя удалить чужой отзыв")
        game_id = review.game_id
        self.reviews.delete(review)
        self.db.flush()
        GameService(self.db).recalculate_rating(game_id)
        self.db.commit()
