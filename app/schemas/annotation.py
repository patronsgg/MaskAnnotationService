import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel


class Type(str, Enum):
    bbox = "bbox"


class AnnotationInSchema(BaseModel):
    image_id: int
    data: dict[str, Any]
    type: Type
    class_id: int


class AnnotationOutSchema(BaseModel):
    id: int
    image_id: int
    data: dict[str, Any]
    class_id: int
    type_id: int
    created_at: datetime.datetime