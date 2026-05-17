from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.game import Game, GameScreenshot
from app.models.order import Order, OrderItem, OrderStatus
from app.models.promo import PromoCode
from app.models.review import Review
from app.models.taxonomy import Developer, Genre, Platform, Publisher
from app.models.user import User, UserRole
from app.utils.text import slugify


GENRES = [
    "Action",
    "RPG",
    "Strategy",
    "Adventure",
    "Racing",
    "Indie",
    "Shooter",
    "Horror",
    "Simulation",
    "Puzzle",
]
PLATFORMS = ["PC", "PlayStation 5", "Xbox Series X|S", "Nintendo Switch", "Steam Deck"]

PROMO_CODES = [
    {
        "code": "DIPLOMA2026",
        "description": "Демонстрационный промокод для защиты диплома.",
        "amount": Decimal("1500.00"),
        "usage_limit": 100,
    },
    {
        "code": "GAMEVAULT",
        "description": "Бонус на первую покупку в магазине.",
        "amount": Decimal("750.00"),
        "usage_limit": 250,
    },
    {
        "code": "LEVELUP",
        "description": "Небольшое пополнение баланса для тестирования checkout.",
        "amount": Decimal("300.00"),
        "usage_limit": None,
    },
]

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
    {
        "title": "Crimson Protocol",
        "description": "Tactical cyberpunk shooter with stealth routes, smart gadgets and compact story missions across a neon megacity.",
        "short_description": "Cyberpunk shooter with stealth and tactical gadgets.",
        "price": Decimal("2799.00"),
        "discount_percent": 25,
        "cover_url": "https://images.unsplash.com/photo-1542751371-adc38448a05e?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2024, 5, 22),
        "developer": "Red Circuit",
        "publisher": "Pixel Forge",
        "genres": ["Action", "Shooter"],
        "platforms": ["PC", "PlayStation 5", "Xbox Series X|S"],
        "screenshots": [
            "https://images.unsplash.com/photo-1552820728-8b83bb6b773f?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1551103782-8ab07afd45c1?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Echoes of the Deep",
        "description": "Atmospheric underwater horror adventure about a lost research station, limited oxygen and strange signals from below.",
        "short_description": "Underwater horror with exploration and survival pressure.",
        "price": Decimal("2199.00"),
        "discount_percent": 0,
        "cover_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2025, 10, 3),
        "developer": "Abyss Room",
        "publisher": "North Harbor",
        "genres": ["Horror", "Adventure"],
        "platforms": ["PC", "PlayStation 5"],
        "screenshots": [
            "https://images.unsplash.com/photo-1518837695005-2083093ee35b?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1559827260-dc66d52bef19?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Orbit Architect",
        "description": "Space station management simulator where players balance power grids, crew morale, research and emergency repairs.",
        "short_description": "Space station builder with systems management.",
        "price": Decimal("1899.00"),
        "discount_percent": 15,
        "cover_url": "https://images.unsplash.com/photo-1454789548928-9efd52dc4031?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2023, 12, 6),
        "developer": "Dockyard Labs",
        "publisher": "OrbitWorks",
        "genres": ["Simulation", "Strategy"],
        "platforms": ["PC", "Steam Deck"],
        "screenshots": [
            "https://images.unsplash.com/photo-1446776877081-d282a0f896e2?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1465101162946-4377e57745c3?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Rune Orchard",
        "description": "Relaxed fantasy farming RPG with seasonal magic, character stories, light combat and handcrafted village quests.",
        "short_description": "Cozy fantasy farming RPG with village stories.",
        "price": Decimal("1599.00"),
        "discount_percent": 5,
        "cover_url": "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2024, 9, 12),
        "developer": "Copper Kite",
        "publisher": "North Harbor",
        "genres": ["RPG", "Simulation", "Indie"],
        "platforms": ["PC", "Nintendo Switch", "Steam Deck"],
        "screenshots": [
            "https://images.unsplash.com/photo-1473773508845-188df298d2d1?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1492496913980-501348b61469?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Glass Labyrinth",
        "description": "First-person puzzle game about reflections, impossible rooms and a quiet mystery hidden inside a museum after hours.",
        "short_description": "Elegant first-person puzzle game about reflections.",
        "price": Decimal("1299.00"),
        "discount_percent": 30,
        "cover_url": "https://images.unsplash.com/photo-1518005020951-eccb494ad742?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2022, 6, 28),
        "developer": "Mirrorline",
        "publisher": "Pixel Forge",
        "genres": ["Puzzle", "Adventure", "Indie"],
        "platforms": ["PC", "Nintendo Switch"],
        "screenshots": [
            "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Iron Rally",
        "description": "Rugged off-road racing with dynamic weather, damage, route planning and split-screen challenges for local sessions.",
        "short_description": "Off-road racing with weather and vehicle damage.",
        "price": Decimal("2399.00"),
        "discount_percent": 0,
        "cover_url": "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2024, 2, 16),
        "developer": "Aurora Drive",
        "publisher": "North Harbor",
        "genres": ["Racing", "Simulation"],
        "platforms": ["PC", "PlayStation 5", "Xbox Series X|S"],
        "screenshots": [
            "https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1517524008697-84bbe3c3fd98?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Skybound Tactics",
        "description": "Turn-based tactics with floating islands, airships, squad synergies and compact battles designed for replayability.",
        "short_description": "Turn-based tactics with islands and airships.",
        "price": Decimal("1999.00"),
        "discount_percent": 10,
        "cover_url": "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2025, 4, 9),
        "developer": "Northstar Studio",
        "publisher": "OrbitWorks",
        "genres": ["Strategy", "RPG", "Indie"],
        "platforms": ["PC", "Steam Deck", "Nintendo Switch"],
        "screenshots": [
            "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "title": "Last Signal",
        "description": "Narrative survival adventure set around a remote radio tower where every transmission changes the route home.",
        "short_description": "Narrative survival adventure around a radio tower.",
        "price": Decimal("1799.00"),
        "discount_percent": 20,
        "cover_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=900&q=80",
        "release_date": date(2023, 10, 31),
        "developer": "Black Lantern",
        "publisher": "North Harbor",
        "genres": ["Adventure", "Horror", "Indie"],
        "platforms": ["PC", "PlayStation 5", "Steam Deck"],
        "screenshots": [
            "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=1200&q=80",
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
        admin = User(
            email="admin@gamevault-shop.com",
            username="admin",
            hashed_password=hash_password("admin123"),
            role=UserRole.admin,
        )
        session.add(admin)
    else:
        admin.username = "admin"
        admin.hashed_password = hash_password("admin123")
        admin.role = UserRole.admin
        admin.is_active = True
    admin.balance = Decimal("0.00")

    user = session.query(User).filter_by(email="user@gamevault-shop.com").first()
    if not user:
        user = User(
            email="user@gamevault-shop.com",
            username="player",
            hashed_password=hash_password("user123"),
            role=UserRole.user,
        )
        session.add(user)
    else:
        user.username = "player"
        user.hashed_password = hash_password("user123")
        user.role = UserRole.user
        user.is_active = True
    user.balance = Decimal("10000.00")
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

    games = session.query(Game).order_by(Game.id).all()
    if games and not session.query(Order).filter_by(user_id=user.id).first():
        order_items = [
            OrderItem(
                game_id=game.id,
                title_snapshot=game.title,
                price=game.final_price,
                quantity=1,
            )
            for game in games
        ]
        total = sum((item.price * item.quantity for item in order_items), Decimal("0.00"))
        session.add(
            Order(
                user_id=user.id,
                status=OrderStatus.paid,
                total_amount=total,
                customer_name=user.username,
                customer_email=user.email,
                phone="+7 900 000-00-00",
                address="Цифровая доставка",
                comment="Демо-заказ для проверки отзывов после покупки.",
                items=order_items,
            ),
        )

    for item in PROMO_CODES:
        promo_code = session.query(PromoCode).filter_by(code=item["code"]).first()
        if not promo_code:
            promo_code = PromoCode(code=item["code"])
            session.add(promo_code)
        promo_code.description = item["description"]
        promo_code.amount = item["amount"]
        promo_code.usage_limit = item["usage_limit"]
        promo_code.is_active = True

    session.commit()


def run() -> None:
    with SessionLocal() as session:
        seed(session)
    print("Seed data has been loaded.")


if __name__ == "__main__":
    run()
