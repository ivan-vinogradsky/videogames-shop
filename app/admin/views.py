from typing import Any

from sqladmin import ModelView

from app.models.cart import CartItem
from app.models.favorite import Favorite
from app.models.game import Game, GameScreenshot
from app.models.order import Order, OrderItem
from app.models.promo import PromoCode, PromoCodeRedemption
from app.models.review import Review
from app.models.taxonomy import Developer, Genre, Platform, Publisher
from app.models.user import User
from app.models.wallet import TopUpRequest


ORDER_STATUS_LABELS = {
    "pending": "Ожидает оплаты",
    "paid": "Оплачен",
    "completed": "Завершён",
    "cancelled": "Отменён",
}

TOP_UP_STATUS_LABELS = {
    "pending": "На проверке",
    "approved": "Подтверждена",
    "rejected": "Отклонена",
}

ROLE_LABELS = {
    "user": "Пользователь",
    "admin": "Администратор",
}


def enum_label(value: Any, labels: dict[str, str]) -> str:
    raw_value = getattr(value, "value", value)
    return labels.get(str(raw_value), str(raw_value))


def format_order_status(model: Order, attribute: str) -> str:
    return enum_label(getattr(model, attribute), ORDER_STATUS_LABELS)


def format_top_up_status(model: TopUpRequest, attribute: str) -> str:
    return enum_label(getattr(model, attribute), TOP_UP_STATUS_LABELS)


def format_user_role(model: User, attribute: str) -> str:
    return enum_label(getattr(model, attribute), ROLE_LABELS)


class UserAdmin(ModelView, model=User):
    name = "пользователь"
    name_plural = "Пользователи"
    icon = "fa-solid fa-users"
    category = "Пользователи"
    can_create = False
    can_delete = False
    column_list = [
        User.id,
        User.email,
        User.username,
        User.role,
        User.balance,
        User.is_active,
        User.created_at,
    ]
    column_labels = {
        User.id: "ID",
        User.email: "Email",
        User.username: "Логин",
        User.role: "Роль",
        User.balance: "Баланс",
        User.is_active: "Активен",
        User.created_at: "Создан",
    }
    column_formatters = {User.role: format_user_role}
    column_formatters_detail = {User.role: format_user_role}
    column_searchable_list = [User.email, User.username]
    column_sortable_list = [User.id, User.email, User.username, User.balance, User.created_at]
    form_columns = [User.email, User.username, User.role, User.balance, User.is_active]


class GameAdmin(ModelView, model=Game):
    name = "игра"
    name_plural = "Игры"
    icon = "fa-solid fa-gamepad"
    category = "Каталог"
    page_size = 25
    column_list = [
        Game.id,
        Game.title,
        Game.slug,
        Game.price,
        Game.discount_percent,
        Game.rating,
        Game.is_active,
        Game.release_date,
    ]
    column_labels = {
        Game.id: "ID",
        Game.title: "Название",
        Game.slug: "Slug",
        Game.description: "Описание",
        Game.short_description: "Краткое описание",
        Game.price: "Цена",
        Game.discount_percent: "Скидка, %",
        Game.cover_url: "Обложка",
        Game.release_date: "Дата релиза",
        Game.developer: "Разработчик",
        Game.publisher: "Издатель",
        Game.genres: "Жанры",
        Game.platforms: "Платформы",
        Game.rating: "Рейтинг",
        Game.is_active: "Активна",
        Game.created_at: "Создана",
        Game.updated_at: "Обновлена",
    }
    column_searchable_list = [Game.title, Game.slug, Game.short_description]
    column_sortable_list = [
        Game.id,
        Game.title,
        Game.price,
        Game.rating,
        Game.release_date,
        Game.created_at,
    ]
    form_columns = [
        Game.title,
        Game.slug,
        Game.short_description,
        Game.description,
        Game.price,
        Game.discount_percent,
        Game.cover_url,
        Game.release_date,
        Game.developer,
        Game.publisher,
        Game.genres,
        Game.platforms,
        Game.rating,
        Game.is_active,
    ]


class GenreAdmin(ModelView, model=Genre):
    name = "жанр"
    name_plural = "Жанры"
    icon = "fa-solid fa-tags"
    category = "Каталог"
    column_list = [Genre.id, Genre.name, Genre.slug]
    column_labels = {Genre.id: "ID", Genre.name: "Название", Genre.slug: "Slug"}
    column_searchable_list = [Genre.name, Genre.slug]
    column_sortable_list = [Genre.id, Genre.name]
    form_columns = [Genre.name, Genre.slug]


class PlatformAdmin(ModelView, model=Platform):
    name = "платформа"
    name_plural = "Платформы"
    icon = "fa-solid fa-desktop"
    category = "Каталог"
    column_list = [Platform.id, Platform.name, Platform.slug]
    column_labels = {Platform.id: "ID", Platform.name: "Название", Platform.slug: "Slug"}
    column_searchable_list = [Platform.name, Platform.slug]
    column_sortable_list = [Platform.id, Platform.name]
    form_columns = [Platform.name, Platform.slug]


class PublisherAdmin(ModelView, model=Publisher):
    name = "издатель"
    name_plural = "Издатели"
    icon = "fa-solid fa-building"
    category = "Каталог"
    column_list = [Publisher.id, Publisher.name]
    column_labels = {Publisher.id: "ID", Publisher.name: "Название"}
    column_searchable_list = [Publisher.name]
    column_sortable_list = [Publisher.id, Publisher.name]
    form_columns = [Publisher.name]


class DeveloperAdmin(ModelView, model=Developer):
    name = "разработчик"
    name_plural = "Разработчики"
    icon = "fa-solid fa-code"
    category = "Каталог"
    column_list = [Developer.id, Developer.name]
    column_labels = {Developer.id: "ID", Developer.name: "Название"}
    column_searchable_list = [Developer.name]
    column_sortable_list = [Developer.id, Developer.name]
    form_columns = [Developer.name]


class GameScreenshotAdmin(ModelView, model=GameScreenshot):
    name = "скриншот"
    name_plural = "Скриншоты"
    icon = "fa-solid fa-image"
    category = "Каталог"
    column_list = [
        GameScreenshot.id,
        GameScreenshot.game,
        GameScreenshot.url,
        GameScreenshot.sort_order,
    ]
    column_labels = {
        GameScreenshot.id: "ID",
        GameScreenshot.game: "Игра",
        GameScreenshot.url: "URL",
        GameScreenshot.sort_order: "Порядок",
    }
    column_sortable_list = [GameScreenshot.id, GameScreenshot.sort_order]
    form_columns = [
        GameScreenshot.game,
        GameScreenshot.url,
        GameScreenshot.sort_order,
    ]


class ReviewAdmin(ModelView, model=Review):
    name = "отзыв"
    name_plural = "Отзывы"
    icon = "fa-solid fa-star"
    category = "Контент"
    column_list = [
        Review.id,
        Review.user,
        Review.game,
        Review.rating,
        Review.is_approved,
        Review.created_at,
    ]
    column_labels = {
        Review.id: "ID",
        Review.user: "Пользователь",
        Review.game: "Игра",
        Review.rating: "Оценка",
        Review.text: "Текст",
        Review.is_approved: "Одобрен",
        Review.created_at: "Создан",
        Review.updated_at: "Обновлён",
    }
    column_searchable_list = [Review.text]
    column_sortable_list = [Review.id, Review.rating, Review.created_at]
    form_columns = [
        Review.user,
        Review.game,
        Review.rating,
        Review.text,
        Review.is_approved,
    ]


class OrderAdmin(ModelView, model=Order):
    name = "заказ"
    name_plural = "Заказы"
    icon = "fa-solid fa-receipt"
    category = "Продажи"
    can_create = False
    can_edit = False
    can_delete = False
    column_list = [
        Order.id,
        Order.user,
        Order.status,
        Order.total_amount,
        Order.customer_email,
        Order.created_at,
    ]
    column_labels = {
        Order.id: "ID",
        Order.user: "Пользователь",
        Order.status: "Статус",
        Order.total_amount: "Сумма",
        Order.customer_name: "Клиент",
        Order.customer_email: "Email",
        Order.phone: "Телефон",
        Order.address: "Адрес",
        Order.comment: "Комментарий",
        Order.items: "Позиции",
        Order.created_at: "Создан",
        Order.updated_at: "Обновлён",
    }
    column_formatters = {Order.status: format_order_status}
    column_formatters_detail = {Order.status: format_order_status}
    column_searchable_list = [Order.customer_name, Order.customer_email, Order.phone]
    column_sortable_list = [Order.id, Order.total_amount, Order.created_at]
    column_details_list = [
        Order.id,
        Order.user,
        Order.status,
        Order.total_amount,
        Order.customer_name,
        Order.customer_email,
        Order.phone,
        Order.address,
        Order.comment,
        Order.items,
        Order.created_at,
        Order.updated_at,
    ]


class OrderItemAdmin(ModelView, model=OrderItem):
    name = "позиция заказа"
    name_plural = "Позиции заказов"
    icon = "fa-solid fa-list"
    category = "Продажи"
    can_create = False
    can_edit = False
    can_delete = False
    column_list = [
        OrderItem.id,
        OrderItem.order,
        OrderItem.game,
        OrderItem.title_snapshot,
        OrderItem.price,
        OrderItem.quantity,
    ]
    column_labels = {
        OrderItem.id: "ID",
        OrderItem.order: "Заказ",
        OrderItem.game: "Игра",
        OrderItem.title_snapshot: "Название на момент покупки",
        OrderItem.price: "Цена",
        OrderItem.quantity: "Количество",
    }
    column_searchable_list = [OrderItem.title_snapshot]
    column_sortable_list = [OrderItem.id, OrderItem.price, OrderItem.quantity]


class CartItemAdmin(ModelView, model=CartItem):
    name = "позиция корзины"
    name_plural = "Корзины"
    icon = "fa-solid fa-cart-shopping"
    category = "Продажи"
    can_create = False
    can_edit = False
    can_delete = False
    column_list = [
        CartItem.id,
        CartItem.user,
        CartItem.game,
        CartItem.quantity,
        CartItem.created_at,
    ]
    column_labels = {
        CartItem.id: "ID",
        CartItem.user: "Пользователь",
        CartItem.game: "Игра",
        CartItem.quantity: "Количество",
        CartItem.created_at: "Добавлено",
    }
    column_sortable_list = [CartItem.id, CartItem.quantity, CartItem.created_at]


class FavoriteAdmin(ModelView, model=Favorite):
    name = "избранное"
    name_plural = "Избранное"
    icon = "fa-solid fa-heart"
    category = "Пользователи"
    can_create = False
    can_edit = False
    can_delete = False
    column_list = [Favorite.id, Favorite.user, Favorite.game, Favorite.created_at]
    column_labels = {
        Favorite.id: "ID",
        Favorite.user: "Пользователь",
        Favorite.game: "Игра",
        Favorite.created_at: "Добавлено",
    }
    column_sortable_list = [Favorite.id, Favorite.created_at]


class TopUpRequestAdmin(ModelView, model=TopUpRequest):
    name = "заявка на пополнение"
    name_plural = "Заявки на пополнение"
    icon = "fa-solid fa-wallet"
    category = "Продажи"
    can_create = False
    can_edit = False
    can_delete = False
    column_list = [
        TopUpRequest.id,
        TopUpRequest.user,
        TopUpRequest.amount,
        TopUpRequest.status,
        TopUpRequest.reviewed_by,
        TopUpRequest.created_at,
    ]
    column_labels = {
        TopUpRequest.id: "ID",
        TopUpRequest.user: "Пользователь",
        TopUpRequest.amount: "Сумма",
        TopUpRequest.status: "Статус",
        TopUpRequest.comment: "Комментарий пользователя",
        TopUpRequest.admin_comment: "Комментарий администратора",
        TopUpRequest.reviewed_by: "Проверил",
        TopUpRequest.reviewed_at: "Проверено",
        TopUpRequest.created_at: "Создана",
        TopUpRequest.updated_at: "Обновлена",
    }
    column_formatters = {TopUpRequest.status: format_top_up_status}
    column_formatters_detail = {TopUpRequest.status: format_top_up_status}
    column_searchable_list = [TopUpRequest.comment, TopUpRequest.admin_comment]
    column_sortable_list = [
        TopUpRequest.id,
        TopUpRequest.amount,
        TopUpRequest.created_at,
    ]
    column_details_list = [
        TopUpRequest.id,
        TopUpRequest.user,
        TopUpRequest.amount,
        TopUpRequest.status,
        TopUpRequest.comment,
        TopUpRequest.admin_comment,
        TopUpRequest.reviewed_by,
        TopUpRequest.reviewed_at,
        TopUpRequest.created_at,
        TopUpRequest.updated_at,
    ]


class PromoCodeAdmin(ModelView, model=PromoCode):
    name = "промокод"
    name_plural = "Промокоды"
    icon = "fa-solid fa-ticket"
    category = "Продажи"
    column_list = [
        PromoCode.id,
        PromoCode.code,
        PromoCode.amount,
        PromoCode.usage_limit,
        PromoCode.used_count,
        PromoCode.is_active,
        PromoCode.ends_at,
    ]
    column_labels = {
        PromoCode.id: "ID",
        PromoCode.code: "Код",
        PromoCode.description: "Описание",
        PromoCode.amount: "Начисление",
        PromoCode.usage_limit: "Лимит",
        PromoCode.used_count: "Активаций",
        PromoCode.is_active: "Активен",
        PromoCode.starts_at: "Начало",
        PromoCode.ends_at: "Окончание",
        PromoCode.created_at: "Создан",
        PromoCode.updated_at: "Обновлён",
    }
    column_searchable_list = [PromoCode.code, PromoCode.description]
    column_sortable_list = [PromoCode.id, PromoCode.code, PromoCode.amount, PromoCode.used_count, PromoCode.created_at]
    form_columns = [
        PromoCode.code,
        PromoCode.description,
        PromoCode.amount,
        PromoCode.usage_limit,
        PromoCode.is_active,
        PromoCode.starts_at,
        PromoCode.ends_at,
    ]


class PromoCodeRedemptionAdmin(ModelView, model=PromoCodeRedemption):
    name = "активация промокода"
    name_plural = "Активации промокодов"
    icon = "fa-solid fa-receipt"
    category = "Продажи"
    can_create = False
    can_edit = False
    can_delete = False
    column_list = [
        PromoCodeRedemption.id,
        PromoCodeRedemption.user,
        PromoCodeRedemption.promo_code,
        PromoCodeRedemption.amount,
        PromoCodeRedemption.created_at,
    ]
    column_labels = {
        PromoCodeRedemption.id: "ID",
        PromoCodeRedemption.user: "Пользователь",
        PromoCodeRedemption.promo_code: "Промокод",
        PromoCodeRedemption.amount: "Начислено",
        PromoCodeRedemption.created_at: "Активирован",
    }
    column_sortable_list = [PromoCodeRedemption.id, PromoCodeRedemption.amount, PromoCodeRedemption.created_at]


ADMIN_VIEWS = [
    UserAdmin,
    GameAdmin,
    GenreAdmin,
    PlatformAdmin,
    PublisherAdmin,
    DeveloperAdmin,
    GameScreenshotAdmin,
    ReviewAdmin,
    OrderAdmin,
    OrderItemAdmin,
    CartItemAdmin,
    FavoriteAdmin,
    TopUpRequestAdmin,
    PromoCodeAdmin,
    PromoCodeRedemptionAdmin,
]
