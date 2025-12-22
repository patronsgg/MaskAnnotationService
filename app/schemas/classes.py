from pydantic import BaseModel


class ClassesInSchema(BaseModel):
    name: str
    red: int
    green: int
    blue: int


class ClassesOutSchema(ClassesInSchema):
    id: int