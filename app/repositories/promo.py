from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.promo import PromoCode, PromoCodeRedemption


class PromoCodeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, promo_code_id: int) -> PromoCode | None:
        return self.db.get(PromoCode, promo_code_id)

    def get_by_code(self, code: str) -> PromoCode | None:
        return self.db.scalar(
            select(PromoCode)
            .where(func.upper(PromoCode.code) == code.upper())
            .options(selectinload(PromoCode.redemptions)),
        )

    def get_by_code_for_update(self, code: str) -> PromoCode | None:
        return self.db.scalar(
            select(PromoCode)
            .where(func.upper(PromoCode.code) == code.upper())
            .with_for_update()
            .execution_options(populate_existing=True),
        )

    def list(self) -> Sequence[PromoCode]:
        return self.db.scalars(select(PromoCode).order_by(PromoCode.created_at.desc())).all()

    def add(self, promo_code: PromoCode) -> PromoCode:
        self.db.add(promo_code)
        return promo_code


class PromoCodeRedemptionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_for_user_code(self, user_id: int, promo_code_id: int) -> PromoCodeRedemption | None:
        return self.db.scalar(
            select(PromoCodeRedemption).where(
                PromoCodeRedemption.user_id == user_id,
                PromoCodeRedemption.promo_code_id == promo_code_id,
            ),
        )

    def list_for_user(self, user_id: int) -> Sequence[PromoCodeRedemption]:
        return self.db.scalars(
            select(PromoCodeRedemption)
            .where(PromoCodeRedemption.user_id == user_id)
            .options(selectinload(PromoCodeRedemption.promo_code))
            .order_by(PromoCodeRedemption.created_at.desc()),
        ).all()

    def add(self, redemption: PromoCodeRedemption) -> PromoCodeRedemption:
        self.db.add(redemption)
        return redemption
