import datetime

from pydantic import BaseModel


class ImageOutSchema(BaseModel):
    id: int
    image_path: str
    mask_path: str
    project_id: int
    created_at: datetime.datetime