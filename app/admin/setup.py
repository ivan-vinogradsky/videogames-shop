from pathlib import Path

from fastapi import FastAPI
from sqladmin import Admin

from app.admin.auth import SQLAdminAuth
from app.admin.views import ADMIN_VIEWS
from app.core.config import get_settings
from app.db.session import engine


def setup_sqladmin(app: FastAPI) -> None:
    settings = get_settings()
    templates_dir = Path(__file__).parent / "templates"
    admin = Admin(
        app=app,
        engine=engine,
        base_url="/sqladmin",
        title="GameVault: администрирование БД",
        templates_dir=str(templates_dir),
        authentication_backend=SQLAdminAuth(secret_key=settings.sqladmin_secret_key),
    )

    for view in ADMIN_VIEWS:
        admin.add_view(view)
