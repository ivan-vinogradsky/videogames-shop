from sqlalchemy import or_, select
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request

from app.core.security import verify_password
from app.db.session import SessionLocal
from app.models.user import User, UserRole


class SQLAdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        login = str(form.get("username", "")).strip()
        password = str(form.get("password", ""))

        if not login or not password:
            return False

        with SessionLocal() as db:
            user = db.scalar(
                select(User).where(or_(User.email == login, User.username == login)),
            )
            if not user or not user.is_active or user.role != UserRole.admin:
                return False
            if not verify_password(password, user.hashed_password):
                return False

            request.session["sqladmin_user_id"] = user.id
            return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        user_id = request.session.get("sqladmin_user_id")
        if not user_id:
            return False

        with SessionLocal() as db:
            user = db.get(User, user_id)
            return bool(user and user.is_active and user.role == UserRole.admin)
