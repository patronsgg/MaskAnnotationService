from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from starlette import status
from starlette.responses import Response

from app.api.auth import get_current_auth_user
from app.dao.classes import insert_classes, get_classes, delete_class_by_id
from app.dao.projects import insert_project, get_projects_db, get_project_db, del_project_db
from app.schemas.classes import ClassesInSchema, ClassesOutSchema
from app.schemas.project import ProjectInsertSchema, ProjectOutSchema
from app.schemas.user import UserSchema

router = APIRouter(prefix="", tags=["Classes"])


@router.post("/project/{project_id}/classes",
             summary="Add new class in project"
             )
async def add_class_in_project(
    project_id: int,
    classes: list[ClassesInSchema],
    user: UserSchema = Depends(get_current_auth_user)
) -> list[ClassesOutSchema]:
    try:
        project = await get_project_db(user, project_id)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Not found")
        return await insert_classes(project, classes)
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Class already exists")


@router.get("/project/{project_id}/classes",
             summary="Get all classes by project"
             )
async def get_classes_by_project(
    project_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> list[ClassesOutSchema]:
    project = await get_project_db(user, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")
    return await get_classes(project)


@router.delete("/project/{project_id}/classes/{class_id}",
             summary="Delete class from project"
             )
async def delete_class(
    project_id: int,
    class_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> Response:
    project = await get_project_db(user, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")

    if await delete_class_by_id(project, class_id):
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")