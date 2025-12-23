import datetime

from pydantic import BaseModel


class TaskOutSchema(BaseModel):
    id: int
    project_id: int
    status: bool
    created_at: datetime.datetime
