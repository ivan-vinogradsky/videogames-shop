from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class TaxonomyBase(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    slug: str | None = Field(default=None, max_length=180)


class TaxonomyCreate(TaxonomyBase):
    pass


class TaxonomyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    slug: str | None = Field(default=None, max_length=180)


class TaxonomyRead(ORMModel):
    id: int
    name: str
    slug: str | None = None


class CompanyRead(ORMModel):
    id: int
    name: str
