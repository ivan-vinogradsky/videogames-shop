from sqlalchemy.orm import Session

from app.exceptions.http import ConflictError, NotFoundError
from app.models.taxonomy import Genre, Platform
from app.repositories.taxonomy import TaxonomyRepository
from app.schemas.taxonomy import TaxonomyCreate, TaxonomyUpdate
from app.utils.text import slugify


class TaxonomyService:
    def __init__(self, db: Session, model: type[Genre] | type[Platform]) -> None:
        self.db = db
        self.model = model
        self.repository = TaxonomyRepository(db, model)

    def list(self) -> list[Genre] | list[Platform]:
        return list(self.repository.list())

    def create(self, payload: TaxonomyCreate) -> Genre | Platform:
        slug = payload.slug or slugify(payload.name)
        if self.repository.get_by_slug(slug):
            raise ConflictError("Slug уже используется")
        if self.repository.get_by_name(payload.name):
            raise ConflictError("Название уже используется")
        item = self.model(name=payload.name, slug=slug)
        self.repository.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item_id: int, payload: TaxonomyUpdate) -> Genre | Platform:
        item = self.repository.get(item_id)
        if not item:
            raise NotFoundError("Сущность не найдена")

        data = payload.model_dump(exclude_unset=True)
        if name := data.get("name"):
            existing = self.repository.get_by_name(name)
            if existing and existing.id != item.id:
                raise ConflictError("Название уже используется")
            item.name = name
        if "slug" in data:
            slug = data["slug"] or slugify(item.name)
            existing = self.repository.get_by_slug(slug)
            if existing and existing.id != item.id:
                raise ConflictError("Slug уже используется")
            item.slug = slug

        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item_id: int) -> None:
        item = self.repository.get(item_id)
        if not item:
            raise NotFoundError("Сущность не найдена")
        self.repository.delete(item)
        self.db.commit()
