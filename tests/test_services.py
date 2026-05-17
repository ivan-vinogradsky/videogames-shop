from decimal import Decimal
from unittest import TestCase

from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.exceptions.http import ConflictError, PermissionDeniedError, ValidationAppError
from app.models import Base
from app.models.cart import CartItem
from app.models.game import Game
from app.models.order import Order, OrderItem, OrderStatus
from app.models.promo import PromoCode
from app.models.review import Review
from app.models.user import User, UserRole
from app.models.wallet import TopUpStatus
from app.schemas.game import GameCreate
from app.schemas.order import CheckoutRequest, OrderStatusUpdate
from app.schemas.promo import PromoCodeRedeemRequest
from app.schemas.review import ReviewCreate
from app.schemas.wallet import TopUpRequestCreate, TopUpRequestStatusUpdate
from app.services.game import GameService
from app.services.order import OrderService
from app.services.promo import PromoCodeService
from app.services.review import ReviewService
from app.services.wallet import WalletService


class ServiceTestCase(TestCase):
    def setUp(self) -> None:
        self.engine = create_engine("sqlite+pysqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
        )
        self.db: Session = self.session_factory()

    def tearDown(self) -> None:
        self.db.close()
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    def create_user(
        self,
        *,
        email: str = "user@example.com",
        username: str = "player",
        balance: Decimal = Decimal("0.00"),
        role: UserRole = UserRole.user,
    ) -> User:
        user = User(
            email=email,
            username=username,
            hashed_password="hashed-password",
            balance=balance,
            role=role,
            is_active=True,
        )
        self.db.add(user)
        self.db.flush()
        return user

    def create_game(
        self,
        *,
        title: str = "Test Game",
        slug: str = "test-game",
        price: Decimal = Decimal("10.00"),
        is_active: bool = True,
    ) -> Game:
        game = Game(
            title=title,
            slug=slug,
            description="A detailed game description for service tests.",
            short_description="A short game description.",
            price=price,
            discount_percent=0,
            rating=Decimal("0.00"),
            is_active=is_active,
        )
        self.db.add(game)
        self.db.flush()
        return game

    def add_paid_order(self, user: User, game: Game) -> Order:
        order = Order(
            user_id=user.id,
            status=OrderStatus.paid,
            total_amount=game.final_price,
            customer_name=user.username,
            customer_email=user.email,
            items=[
                OrderItem(
                    game_id=game.id,
                    title_snapshot=game.title,
                    price=game.final_price,
                    quantity=1,
                ),
            ],
        )
        self.db.add(order)
        self.db.flush()
        return order

    def test_checkout_deducts_balance_and_clears_cart(self) -> None:
        user = self.create_user(balance=Decimal("100.00"))
        game = self.create_game(price=Decimal("40.00"))
        self.db.add(CartItem(user_id=user.id, game_id=game.id, quantity=2))
        self.db.flush()

        order = OrderService(self.db).checkout(
            user,
            CheckoutRequest(customer_name="Player", customer_email=user.email),
        )

        self.db.refresh(user)
        self.assertEqual(Decimal(order.total_amount), Decimal("80.00"))
        self.assertEqual(Decimal(user.balance), Decimal("20.00"))
        self.assertEqual(self.db.query(CartItem).filter_by(user_id=user.id).count(), 0)

    def test_order_cancellation_refunds_and_reactivation_charges(self) -> None:
        user = self.create_user(balance=Decimal("20.00"))
        game = self.create_game(price=Decimal("30.00"))
        order = self.add_paid_order(user, game)

        OrderService(self.db).update_status(
            order.id,
            OrderStatusUpdate(status=OrderStatus.cancelled),
        )
        self.db.refresh(user)
        self.assertEqual(Decimal(user.balance), Decimal("50.00"))

        OrderService(self.db).update_status(
            order.id,
            OrderStatusUpdate(status=OrderStatus.paid),
        )
        self.db.refresh(user)
        self.assertEqual(Decimal(user.balance), Decimal("20.00"))

    def test_promo_code_redeem_updates_balance_and_respects_limit(self) -> None:
        user = self.create_user(balance=Decimal("10.00"))
        other_user = self.create_user(
            email="other@example.com",
            username="other",
            balance=Decimal("0.00"),
        )
        promo_code = PromoCode(
            code="BONUS",
            amount=Decimal("15.00"),
            usage_limit=1,
            is_active=True,
        )
        self.db.add(promo_code)
        self.db.flush()

        response = PromoCodeService(self.db).redeem(
            user,
            PromoCodeRedeemRequest(code="bonus"),
        )

        self.assertEqual(response.balance, Decimal("25.00"))
        self.assertEqual(self.db.get(PromoCode, promo_code.id).used_count, 1)
        with self.assertRaises(ConflictError):
            PromoCodeService(self.db).redeem(
                other_user,
                PromoCodeRedeemRequest(code="BONUS"),
            )

    def test_top_up_approval_adds_balance_once(self) -> None:
        user = self.create_user(balance=Decimal("0.00"))
        admin = self.create_user(
            email="admin@example.com",
            username="admin",
            role=UserRole.admin,
        )
        top_up = WalletService(self.db).create_top_up_request(
            user,
            TopUpRequestCreate(amount=Decimal("50.00")),
        )

        WalletService(self.db).update_status(
            top_up.id,
            TopUpRequestStatusUpdate(status=TopUpStatus.approved),
            admin,
        )
        self.db.refresh(user)
        self.assertEqual(Decimal(user.balance), Decimal("50.00"))

        with self.assertRaises(ConflictError):
            WalletService(self.db).update_status(
                top_up.id,
                TopUpRequestStatusUpdate(status=TopUpStatus.approved),
                admin,
            )
        self.db.refresh(user)
        self.assertEqual(Decimal(user.balance), Decimal("50.00"))

    def test_review_requires_purchase(self) -> None:
        user = self.create_user()
        game = self.create_game()

        with self.assertRaises(PermissionDeniedError):
            ReviewService(self.db).create(
                user,
                game.id,
                ReviewCreate(rating=5, text="Great game."),
            )

        self.add_paid_order(user, game)
        review = ReviewService(self.db).create(
            user,
            game.id,
            ReviewCreate(rating=5, text="Great game."),
        )

        self.assertEqual(review.rating, 5)

    def test_rating_ignores_unapproved_reviews(self) -> None:
        user = self.create_user()
        other_user = self.create_user(email="other@example.com", username="other")
        game = self.create_game()
        self.db.add_all(
            [
                Review(
                    user_id=user.id,
                    game_id=game.id,
                    rating=5,
                    text="Approved review.",
                    is_approved=True,
                ),
                Review(
                    user_id=other_user.id,
                    game_id=game.id,
                    rating=1,
                    text="Hidden review.",
                    is_approved=False,
                ),
            ],
        )
        self.db.flush()

        GameService(self.db).recalculate_rating(game.id)
        self.db.commit()
        self.db.refresh(game)

        self.assertEqual(Decimal(game.rating).quantize(Decimal("0.01")), Decimal("5.00"))

    def test_game_create_rejects_missing_taxonomy_ids(self) -> None:
        payload = GameCreate(
            title="Missing Genre Game",
            description="A detailed game description for validation tests.",
            short_description="Short validation description.",
            price=Decimal("10.00"),
            genre_ids=[999],
        )

        with self.assertRaises(ValidationAppError):
            GameService(self.db).create_game(payload)
        self.assertEqual(self.db.query(Game).count(), 0)

    def test_production_settings_require_real_secrets_and_secure_cookies(self) -> None:
        with self.assertRaises(ValidationError):
            Settings(environment="production")
        with self.assertRaises(ValidationError):
            Settings(
                environment="production",
                jwt_secret_key="change-this-secret",
                sqladmin_secret_key="test-sqladmin-secret",
                auth_cookie_secure=True,
            )

        settings = Settings(
            environment="production",
            jwt_secret_key="test-jwt-secret",
            sqladmin_secret_key="test-sqladmin-secret",
            auth_cookie_secure=True,
        )
        self.assertTrue(settings.auth_cookie_secure)
