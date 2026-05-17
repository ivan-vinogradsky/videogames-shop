from fastapi import APIRouter, Depends, File, UploadFile

from app.dependencies.auth import require_admin
from app.schemas.upload import UploadedImageRead
from app.services.upload import UploadService


router = APIRouter(dependencies=[Depends(require_admin)])


@router.post("/images", response_model=UploadedImageRead)
async def upload_image(
    file: UploadFile = File(...),
) -> UploadedImageRead:
    return await UploadService().save_game_image(file)
