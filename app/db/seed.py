from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.game import Game, GameScreenshot
from app.models.review import Review
from app.models.taxonomy import Developer, Genre, Platform, Publisher
from app.models.user import User, UserRole
from app.utils.text import slugify


GENRES = ["Action", "RPG", "Strategy", "Adventure", "Racing", "Indie"]
PLATFORMS = ["PC", "PlayStation 5", "Xbox Series X|S", "Nintendo Switch"]

GAMES = [
    {
        "title": "Neon Drift",
        "description": "Futuristic arcade racing with night city tracks, synth soundtrack and flexible car upgrades.",
        "short_description": "High-speed neon racing with stylish city tracks.",
        "price": Decimal("2499.00"),
        "discount_percent": 20,
        "cover_url": "https://images.unsplash.com/photo-1511512578047-dfb367046420?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2025, 3, 14),
        "developer": "Aurora Drive",
        "publisher": "Pixel Forge",
        "genres": ["Racing", "Indie"],
        "platforms": ["PC", "PlayStation 5", "Xbox Series X|S"],
        "screenshots": [
            "https://images.unsplash.com/photo-1511882150382-421056c89033?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1560253023-3ec5d502959f?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Stellar Frontier",
        "description": "A story-rich RPG about colony ships, alien diplomacy and tactical squad battles on distant planets.",
        "short_description": "Space RPG with diplomacy and tactical battles.",
        "price": Decimal("3499.00"),
        "discount_percent": 10,
        "cover_url": "https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2024, 11, 8),
        "developer": "Northstar Studio",
        "publisher": "OrbitWorks",
        "genres": ["RPG", "Strategy"],
        "platforms": ["PC", "Xbox Series X|S"],
        "screenshots": [
            "https://images.unsplash.com/photo-1462331940025-496dfbfc7564?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Shadow Keepers",
        "description": "Dark fantasy action adventure where players explore ruined castles, solve secrets and master melee combat.",
        "short_description": "Dark fantasy action adventure with castle exploration.",
        "price": Decimal("2999.00"),
        "discount_percent": 0,
        "cover_url": "https://images.unsplash.com/photo-1518709268805-4e9042af2176?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2025, 1, 25),
        "developer": "Black Lantern",
        "publisher": "Pixel Forge",
        "genres": ["Action", "Adventure"],
        "platforms": ["PC", "PlayStation 5"],
        "screenshots": [
            "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Tiny Kingdoms",
        "description": "Accessible strategy game with cozy visuals, short campaigns and deep city-building decisions.",
        "short_description": "Cozy strategy about compact kingdoms and trade.",
        "price": Decimal("1499.00"),
        "discount_percent": 15,
        "cover_url": "https://images.unsplash.com/photo-1550745165-9bc0b252726f?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2023, 8, 18),
        "developer": "Copper Kite",
        "publisher": "OrbitWorks",
        "genres": ["Strategy", "Indie"],
        "platforms": ["PC", "Nintendo Switch"],
        "screenshots": [
            "https://images.unsplash.com/photo-1519669556878-63bdad8a1a49?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1611996575749-79a3a250f948?auto=format&fit=crop&w=1200&q=80",
        ],
    },
]


def get_or_create(session: Session, model: type, **values):
    item = session.query(model).filter_by(**values).first()
    if item:
        return item
    item = model(**values)
    session.add(item)
    session.flush()
    return item


def seed(session: Session) -> None:
    admin = session.query(User).filter_by(email="admin@gamevault-shop.com").first()
    if not admin:
        session.add(
            User(
                email="admin@gamevault-shop.com",
                username="admin",
                hashed_password=hash_password("admin123"),
                role=UserRole.admin,
            ),
        )

    user = session.query(User).filter_by(email="user@gamevault-shop.com").first()
    if not user:
        user = User(
            email="user@gamevault-shop.com",
            username="player",
            hashed_password=hash_password("user123"),
            role=UserRole.user,
        )
        session.add(user)
    session.flush()

    genres = {
        name: get_or_create(session, Genre, name=name, slug=slugify(name))
        for name in GENRES
    }
    platforms = {
        name: get_or_create(session, Platform, name=name, slug=slugify(name))
        for name in PLATFORMS
    }

    for item in GAMES:
        slug = slugify(item["title"])
        game = session.query(Game).filter_by(slug=slug).first()
        if game:
            continue
        developer = get_or_create(session, Developer, name=item["developer"])
        publisher = get_or_create(session, Publisher, name=item["publisher"])
        game = Game(
            title=item["title"],
            slug=slug,
            description=item["description"],
            short_description=item["short_description"],
            price=item["price"],
            discount_percent=item["discount_percent"],
            cover_url=item["cover_url"],
            release_date=item["release_date"],
            developer=developer,
            publisher=publisher,
            genres=[genres[name] for name in item["genres"]],
            platforms=[platforms[name] for name in item["platforms"]],
            screenshots=[
                GameScreenshot(url=url, sort_order=index)
                for index, url in enumerate(item["screenshots"])
            ],
        )
        session.add(game)
        session.flush()
        session.add(
            Review(
                user_id=user.id,
                game_id=game.id,
                rating=5 if item["discount_percent"] else 4,
                text="Отличная игра для демонстрации магазина и тестирования отзывов.",
            ),
        )
        game.rating = Decimal("5.00") if item["discount_percent"] else Decimal("4.00")

    session.commit()


def run() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed(session)
    print("Seed data has been loaded.")


if __name__ == "__main__":
    run()
