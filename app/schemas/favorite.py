from datetime import datetime

from app.schemas.common import ORMModel
from app.schemas.game import GameRead


class FavoriteRead(ORMModel):
    id: int
    game: GameRead
    created_at: datetime
