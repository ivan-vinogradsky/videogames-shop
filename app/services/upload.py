from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import get_settings
from app.exceptions.http import ValidationAppError
from app.schemas.upload import UploadedImageRead


ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/avif": ".avif",
}


class UploadService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.media_dir = Path(self.settings.media_dir)

    async def save_game_image(self, file: UploadFile) -> UploadedImageRead:
        content_type = file.content_type or ""
        if content_type not in ALLOWED_IMAGE_TYPES:
            raise ValidationAppError("Можно загружать только изображения JPG, PNG, WEBP, GIF или AVIF")

        content = await file.read()
        max_size = self.settings.max_upload_size_mb * 1024 * 1024
        if not content:
            raise ValidationAppError("Файл пустой")
        if len(content) > max_size:
            raise ValidationAppError(f"Размер файла не должен превышать {self.settings.max_upload_size_mb} МБ")

        upload_dir = self.media_dir / "games"
        upload_dir.mkdir(parents=True, exist_ok=True)

        extension = ALLOWED_IMAGE_TYPES[content_type]
        filename = f"{uuid4().hex}{extension}"
        path = upload_dir / filename
        path.write_bytes(content)

        return UploadedImageRead(
            url=f"{self.settings.media_url_prefix.rstrip('/')}/games/{filename}",
            filename=filename,
            content_type=content_type,
            size=len(content),
        )
