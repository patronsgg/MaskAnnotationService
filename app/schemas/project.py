import datetime
from typing import Optional

from pydantic import BaseModel


class ProjectInsertSchema(BaseModel):
    name: str
    description: Optional[str]


class ProjectOutSchema(ProjectInsertSchema):
    id: int
    local_path: str
    created_at: datetime.datetime
