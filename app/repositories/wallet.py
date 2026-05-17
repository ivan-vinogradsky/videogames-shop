from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.wallet import TopUpRequest, TopUpStatus


class TopUpRequestRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, request_id: int) -> TopUpRequest | None:
        return self.db.scalar(
            select(TopUpRequest)
            .where(TopUpRequest.id == request_id)
            .options(selectinload(TopUpRequest.user)),
        )

    def get_for_update(self, request_id: int) -> TopUpRequest | None:
        return self.db.scalar(
            select(TopUpRequest)
            .where(TopUpRequest.id == request_id)
            .with_for_update()
            .execution_options(populate_existing=True),
        )

    def list_for_user(self, user_id: int) -> Sequence[TopUpRequest]:
        return self.db.scalars(
            select(TopUpRequest)
            .where(TopUpRequest.user_id == user_id)
            .order_by(TopUpRequest.created_at.desc()),
        ).all()

    def list_all(self) -> Sequence[TopUpRequest]:
        return self.db.scalars(
            select(TopUpRequest)
            .options(selectinload(TopUpRequest.user))
            .order_by(TopUpRequest.created_at.desc()),
        ).all()

    def pending_count(self) -> int:
        return self.db.scalar(
            select(func.count(TopUpRequest.id)).where(TopUpRequest.status == TopUpStatus.pending),
        ) or 0

    def add(self, request: TopUpRequest) -> TopUpRequest:
        self.db.add(request)
        return request
