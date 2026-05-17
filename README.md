# GameVault Backend

FastAPI backend for the video games shop diploma project. Auth uses PyJWT access/refresh tokens in HttpOnly cookies and Argon2 for password hashing.

## Local commands

```bash
uv sync
uv run alembic upgrade head
uv run python -m app.db.seed
uv run uvicorn app.main:app --reload
uv run python -m unittest discover -s tests
```

OpenAPI documentation:

- http://localhost:8000/docs
- http://localhost:8000/redoc

SQLAdmin technical database panel:

- http://localhost:8000/sqladmin
- Login with a seeded admin account: `admin@gamevault-shop.com` / `admin123`

Uploaded media:

- Public URL prefix: `/media`
- Admin upload endpoint: `POST /api/admin/uploads/images`

Demo promo codes are seeded by `app.db.seed`: `DIPLOMA2026`, `GAMEVAULT`, `LEVELUP`. Reviews are accepted only for games that exist in a paid or completed order of the current user.

Production mode requires custom `JWT_SECRET_KEY`, custom `SQLADMIN_SECRET_KEY`, and `AUTH_COOKIE_SECURE=true`.
