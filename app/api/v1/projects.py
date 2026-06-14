from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from starlette import status
from starlette.responses import Response

from app.api.auth import get_current_auth_user
from app.dao.projects import insert_project, get_projects_db, get_project_db, del_project_db
from app.schemas.project import ProjectInsertSchema, ProjectOutSchema
from app.schemas.user import UserSchema

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("/",
             summary="Create new project"
             )
async def add_project(
    project_in: ProjectInsertSchema,
    user: UserSchema = Depends(get_current_auth_user)
) -> dict[str, int]:
    try:
        project_id = await insert_project(user, project_in)
        if project_id:
            return {"project_id": project_id}
        else:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                detail="Internal server error")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Project already exists")


@router.get("/",
             summary="Get all projects by user"
             )
async def get_projects(
    user: UserSchema = Depends(get_current_auth_user)
) -> list[ProjectOutSchema]:
    return await get_projects_db(user)


@router.get("/{project_id}",
             summary="Get current projects by user"
             )
async def get_project(
    project_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> ProjectOutSchema:
    res = await get_project_db(user, project_id)
    if res:
        return res
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")


@router.delete("/{project_id}",
             summary="Delete current projects by user"
             )
async def del_project(
    project_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> Response:
    res = await del_project_db(user, project_id)
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
