from __future__ import annotations

from collections.abc import Sequence
from typing import TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.taxonomy import Developer, Genre, Platform, Publisher


TaxonomyModel = TypeVar("TaxonomyModel", Genre, Platform)
CompanyModel = TypeVar("CompanyModel", Developer, Publisher)


class TaxonomyRepository:
    def __init__(self, db: Session, model: type[TaxonomyModel]) -> None:
        self.db = db
        self.model = model

    def get(self, item_id: int) -> TaxonomyModel | None:
        return self.db.get(self.model, item_id)

    def get_by_slug(self, slug: str) -> TaxonomyModel | None:
        return self.db.scalar(select(self.model).where(self.model.slug == slug))

    def get_by_name(self, name: str) -> TaxonomyModel | None:
        return self.db.scalar(select(self.model).where(self.model.name == name))

    def list(self) -> Sequence[TaxonomyModel]:
        return self.db.scalars(select(self.model).order_by(self.model.name)).all()

    def list_by_ids(self, ids: list[int]) -> list[TaxonomyModel]:
        if not ids:
            return []
        return list(self.db.scalars(select(self.model).where(self.model.id.in_(ids))).all())

    def add(self, item: TaxonomyModel) -> TaxonomyModel:
        self.db.add(item)
        return item

    def delete(self, item: TaxonomyModel) -> None:
        self.db.delete(item)


class CompanyRepository:
    def __init__(self, db: Session, model: type[CompanyModel]) -> None:
        self.db = db
        self.model = model

    def get_by_name(self, name: str) -> CompanyModel | None:
        return self.db.scalar(select(self.model).where(self.model.name == name))

    def find_or_create(self, name: str | None) -> CompanyModel | None:
        cleaned = (name or "").strip()
        if not cleaned:
            return None
        item = self.get_by_name(cleaned)
        if item:
            return item
        item = self.model(name=cleaned)
        self.db.add(item)
        self.db.flush()
        return item
