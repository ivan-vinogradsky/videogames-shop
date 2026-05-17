from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.exceptions.http import ConflictError, NotFoundError, ValidationAppError
from app.models.user import User
from app.models.wallet import TopUpRequest, TopUpStatus
from app.repositories.user import UserRepository
from app.repositories.wallet import TopUpRequestRepository
from app.schemas.wallet import TopUpRequestCreate, TopUpRequestStatusUpdate


class WalletService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.requests = TopUpRequestRepository(db)
        self.users = UserRepository(db)

    def list_for_user(self, user: User) -> list[TopUpRequest]:
        return list(self.requests.list_for_user(user.id))

    def list_all(self) -> list[TopUpRequest]:
        return list(self.requests.list_all())

    def create_top_up_request(self, user: User, payload: TopUpRequestCreate) -> TopUpRequest:
        amount = Decimal(payload.amount).quantize(Decimal("0.01"))
        if amount <= 0:
            raise ValidationAppError("Сумма пополнения должна быть больше нуля")

        request = TopUpRequest(
            user_id=user.id,
            amount=amount,
            comment=payload.comment,
        )
        self.requests.add(request)
        self.db.commit()
        self.db.refresh(request)
        return request

    def update_status(
        self,
        request_id: int,
        payload: TopUpRequestStatusUpdate,
        admin: User,
    ) -> TopUpRequest:
        request = self.requests.get_for_update(request_id)
        if not request:
            raise NotFoundError("Заявка на пополнение не найдена")
        locked_user = self.users.get_by_id_for_update(request.user_id)
        if not locked_user:
            raise NotFoundError("User not found")

        if request.status != TopUpStatus.pending:
            raise ConflictError("Заявка уже обработана")
        if payload.status == TopUpStatus.pending:
            raise ValidationAppError("Нельзя вернуть заявку в статус ожидания")

        request.status = payload.status
        request.admin_comment = payload.admin_comment
        request.reviewed_by_id = admin.id
        request.reviewed_at = datetime.now(UTC)

        if payload.status == TopUpStatus.approved:
            locked_user.balance = Decimal(locked_user.balance or 0) + Decimal(request.amount)

        self.db.commit()
        return self.requests.get(request.id) or request
