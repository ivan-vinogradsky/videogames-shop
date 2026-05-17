from decimal import Decimal

from sqlalchemy.orm import Session

from app.exceptions.http import ConflictError, NotFoundError, ValidationAppError
from app.models.game import Game
from app.models.taxonomy import Developer, Genre, Platform, Publisher
from app.repositories.game import GameRepository
from app.repositories.review import ReviewRepository
from app.repositories.taxonomy import CompanyRepository, TaxonomyRepository
from app.schemas.common import PaginationMeta
from app.schemas.game import GameCreate, GameListResponse, GameRead, GameUpdate
from app.utils.text import slugify


class GameService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.games = GameRepository(db)
        self.genres = TaxonomyRepository(db, Genre)
        self.platforms = TaxonomyRepository(db, Platform)
        self.developers = CompanyRepository(db, Developer)
        self.publishers = CompanyRepository(db, Publisher)
        self.reviews = ReviewRepository(db)

    def list_games(
        self,
        *,
        page: int,
        size: int,
        search: str | None,
        genre_id: int | None,
        platform_id: int | None,
        min_price: float | None,
        max_price: float | None,
        sort: str,
        active_only: bool = True,
    ) -> GameListResponse:
        items, total = self.games.list(
            page=page,
            size=size,
            search=search,
            genre_id=genre_id,
            platform_id=platform_id,
            min_price=min_price,
            max_price=max_price,
            sort=sort,
            active_only=active_only,
        )
        return GameListResponse(
            items=[GameRead.model_validate(item) for item in items],
            meta=PaginationMeta.create(total=total, page=page, size=size),
        )

    def get_by_slug(self, slug: str) -> Game:
        game = self.games.get_by_slug(slug)
        if not game:
            raise NotFoundError("Игра не найдена")
        return game

    def get_by_id(self, game_id: int) -> Game:
        game = self.games.get(game_id)
        if not game:
            raise NotFoundError("Игра не найдена")
        return game

    def create_game(self, payload: GameCreate) -> Game:
        genres = self._list_taxonomy_by_ids(self.genres, payload.genre_ids, "Genres")
        platforms = self._list_taxonomy_by_ids(
            self.platforms,
            payload.platform_ids,
            "Platforms",
        )
        slug = self._unique_slug(payload.slug or payload.title)
        developer = self.developers.find_or_create(payload.developer_name)
        publisher = self.publishers.find_or_create(payload.publisher_name)
        game = Game(
            title=payload.title,
            slug=slug,
            description=payload.description,
            short_description=payload.short_description,
            price=payload.price,
            discount_percent=payload.discount_percent,
            cover_url=payload.cover_url,
            release_date=payload.release_date,
            is_active=payload.is_active,
            developer=developer,
            publisher=publisher,
        )
        self.games.add(game)
        self.db.flush()
        self.games.set_relations(
            game,
            genres=genres,
            platforms=platforms,
            developer=developer,
            publisher=publisher,
            screenshot_urls=payload.screenshot_urls,
        )
        self.db.commit()
        self.db.refresh(game)
        return self.games.get(game.id) or game

    def update_game(self, game_id: int, payload: GameUpdate) -> Game:
        game = self.get_by_id(game_id)
        data = payload.model_dump(exclude_unset=True)

        if "slug" in data or "title" in data:
            wanted_slug = data.get("slug") or data.get("title") or game.title
            slug = slugify(wanted_slug)
            existing = self.games.get_by_slug_any(slug)
            if existing and existing.id != game.id:
                raise ConflictError("Slug уже используется")
            game.slug = slug

        scalar_fields = [
            "title",
            "description",
            "short_description",
            "price",
            "discount_percent",
            "cover_url",
            "release_date",
            "is_active",
        ]
        for field in scalar_fields:
            if field in data:
                setattr(game, field, data[field])

        developer = None
        publisher = None
        if "developer_name" in data:
            developer = self.developers.find_or_create(data["developer_name"])
            game.developer = developer
        if "publisher_name" in data:
            publisher = self.publishers.find_or_create(data["publisher_name"])
            game.publisher = publisher

        genres = (
            self._list_taxonomy_by_ids(self.genres, data["genre_ids"], "Genres")
            if "genre_ids" in data
            else None
        )
        platforms = (
            self._list_taxonomy_by_ids(self.platforms, data["platform_ids"], "Platforms")
            if "platform_ids" in data
            else None
        )

        self.games.set_relations(
            game,
            genres=genres,
            platforms=platforms,
            developer=developer,
            publisher=publisher,
            screenshot_urls=data.get("screenshot_urls") if "screenshot_urls" in data else None,
        )
        self.db.commit()
        self.db.refresh(game)
        return self.games.get(game.id) or game

    def delete_game(self, game_id: int) -> None:
        game = self.get_by_id(game_id)
        self.games.delete(game)
        self.db.commit()

    def recalculate_rating(self, game_id: int) -> None:
        game = self.games.get(game_id)
        if not game:
            return
        game.rating = Decimal(str(round(self.reviews.average_for_game(game_id), 2)))
        self.db.flush()

    def _unique_slug(self, value: str) -> str:
        base = slugify(value)
        slug = base
        counter = 2
        while self.games.get_by_slug_any(slug):
            slug = f"{base}-{counter}"
            counter += 1
        return slug

    def _list_taxonomy_by_ids(
        self,
        repository: TaxonomyRepository,
        ids: list[int],
        label: str,
    ) -> list[Genre] | list[Platform]:
        items = repository.list_by_ids(ids)
        missing_ids = sorted(set(ids) - {item.id for item in items})
        if missing_ids:
            values = ", ".join(str(item_id) for item_id in missing_ids)
            raise ValidationAppError(f"{label} not found: {values}")
        return items
