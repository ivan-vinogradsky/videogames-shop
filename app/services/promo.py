from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions.http import ConflictError, NotFoundError, ValidationAppError
from app.models.promo import PromoCodeRedemption
from app.models.user import User
from app.repositories.promo import PromoCodeRedemptionRepository, PromoCodeRepository
from app.repositories.user import UserRepository
from app.schemas.promo import PromoCodeRedeemRequest, PromoCodeRedeemResponse


class PromoCodeService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.promo_codes = PromoCodeRepository(db)
        self.redemptions = PromoCodeRedemptionRepository(db)
        self.users = UserRepository(db)

    def redeem(self, user: User, payload: PromoCodeRedeemRequest) -> PromoCodeRedeemResponse:
        locked_user = self.users.get_by_id_for_update(user.id)
        if not locked_user or not locked_user.is_active:
            raise NotFoundError("User not found")

        promo_code = self.promo_codes.get_by_code_for_update(payload.code)
        if not promo_code:
            raise NotFoundError("Промокод не найден")

        now = datetime.now(UTC)
        if not promo_code.is_active:
            raise ValidationAppError("Промокод отключен")
        if promo_code.starts_at and promo_code.starts_at > now:
            raise ValidationAppError("Промокод еще не активен")
        if promo_code.ends_at and promo_code.ends_at < now:
            raise ValidationAppError("Срок действия промокода истек")
        if promo_code.usage_limit is not None and promo_code.used_count >= promo_code.usage_limit:
            raise ConflictError("Лимит активаций промокода исчерпан")
        if self.redemptions.get_for_user_code(locked_user.id, promo_code.id):
            raise ConflictError("Вы уже активировали этот промокод")

        amount = Decimal(promo_code.amount).quantize(Decimal("0.01"))
        if amount <= 0:
            raise ValidationAppError("Промокод не может начислить нулевую сумму")

        locked_user.balance = Decimal(locked_user.balance or 0) + amount
        promo_code.used_count += 1
        self.redemptions.add(
            PromoCodeRedemption(
                user_id=locked_user.id,
                promo_code_id=promo_code.id,
                amount=amount,
            ),
        )

        try:
            self.db.commit()
        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError("Вы уже активировали этот промокод") from error

        self.db.refresh(locked_user)
        return PromoCodeRedeemResponse(
            message="Промокод активирован",
            amount=amount,
            balance=Decimal(locked_user.balance).quantize(Decimal("0.01")),
            promo_code=promo_code.code,
        )
