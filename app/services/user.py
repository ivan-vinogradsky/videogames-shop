from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.exceptions.http import ConflictError, NotFoundError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import AdminUserUpdate, UserUpdate


class UserService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)

    def list_users(self) -> list[User]:
        return list(self.users.list())

    def update_profile(self, user: User, payload: UserUpdate) -> User:
        data = payload.model_dump(exclude_unset=True)
        if email := data.get("email"):
            existing = self.users.get_by_email(email)
            if existing and existing.id != user.id:
                raise ConflictError("Email уже используется")
            user.email = email
        if username := data.get("username"):
            existing = self.users.get_by_username(username)
            if existing and existing.id != user.id:
                raise ConflictError("Username уже используется")
            user.username = username
        if password := data.get("password"):
            user.hashed_password = hash_password(password)
        self.db.commit()
        self.db.refresh(user)
        return user

    def admin_update_user(self, user_id: int, payload: AdminUserUpdate) -> User:
        user = self.users.get_by_id(user_id)
        if not user:
            raise NotFoundError("Пользователь не найден")

        data = payload.model_dump(exclude_unset=True)
        if email := data.get("email"):
            existing = self.users.get_by_email(email)
            if existing and existing.id != user.id:
                raise ConflictError("Email уже используется")
            user.email = email
        if username := data.get("username"):
            existing = self.users.get_by_username(username)
            if existing and existing.id != user.id:
                raise ConflictError("Username уже используется")
            user.username = username
        if "role" in data:
            user.role = data["role"]
        if "is_active" in data:
            user.is_active = data["is_active"]

        self.db.commit()
        self.db.refresh(user)
        return user

    def deactivate_user(self, user_id: int) -> None:
        user = self.users.get_by_id(user_id)
        if not user:
            raise NotFoundError("Пользователь не найден")
        user.is_active = False
        self.db.commit()
