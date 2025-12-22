from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from starlette import status

from app.api.auth import get_current_auth_user
from app.dao.projects import insert_project, get_projects
from app.schemas.project import ProjectInsertSchema, ProjectOutSchema
from app.schemas.user import UserSchema

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("/",
             summary="Create new project"
             )
async def add_project(
    project_in: ProjectInsertSchema,
    user: UserSchema = Depends(get_current_auth_user)
):
    try:
        project_id = await insert_project(user, project_in)
        if project_id:
            return {"project_id": project_id}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Project already exists")
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Internal error")


@router.get("/",
             summary="Get all projects by user"
             )
async def get_project(
    user: UserSchema = Depends(get_current_auth_user)
) -> list[ProjectOutSchema]:
    try:
        return await get_projects(user)
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Internal error")