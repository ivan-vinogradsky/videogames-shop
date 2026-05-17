from pydantic import BaseModel


class UploadedImageRead(BaseModel):
    url: str
    filename: str
    content_type: str
    size: int
