from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.promo import PromoCodeRedeemRequest, PromoCodeRedeemResponse
from app.services.promo import PromoCodeService


router = APIRouter()


@router.post("/redeem", response_model=PromoCodeRedeemResponse)
def redeem_promo_code(
    payload: PromoCodeRedeemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PromoCodeRedeemResponse:
    return PromoCodeService(db).redeem(current_user, payload)
