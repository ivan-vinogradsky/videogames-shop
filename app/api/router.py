from fastapi import APIRouter

from app.api.routes import admin, auth, cart, favorites, games, genres, orders, platforms, promo, reviews, uploads, users, wallet


api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(games.public_router, prefix="/games", tags=["Games"])
api_router.include_router(games.admin_router, prefix="/admin/games", tags=["Admin games"])
api_router.include_router(genres.public_router, prefix="/genres", tags=["Genres"])
api_router.include_router(genres.admin_router, prefix="/admin/genres", tags=["Admin genres"])
api_router.include_router(platforms.public_router, prefix="/platforms", tags=["Platforms"])
api_router.include_router(platforms.admin_router, prefix="/admin/platforms", tags=["Admin platforms"])
api_router.include_router(cart.router, prefix="/cart", tags=["Cart"])
api_router.include_router(favorites.router, prefix="/favorites", tags=["Favorites"])
api_router.include_router(orders.router, prefix="/orders", tags=["Orders"])
api_router.include_router(orders.admin_router, prefix="/admin/orders", tags=["Admin orders"])
api_router.include_router(wallet.router, tags=["Wallet"])
api_router.include_router(wallet.admin_router, prefix="/admin", tags=["Admin wallet"])
api_router.include_router(promo.router, prefix="/promo-codes", tags=["Promo codes"])
api_router.include_router(reviews.router, tags=["Reviews"])
api_router.include_router(reviews.admin_router, prefix="/admin/reviews", tags=["Admin reviews"])
api_router.include_router(uploads.router, prefix="/admin/uploads", tags=["Admin uploads"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"])
