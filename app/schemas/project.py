from typing import Optional

from pydantic import BaseModel


class ProjectInsertSchema(BaseModel):
    name: str
    description: Optional[str]

