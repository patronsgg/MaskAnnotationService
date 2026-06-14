from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from starlette import status
from starlette.responses import Response

from app.api.auth import get_current_auth_user
from app.dao.projects import get_project_db
from app.dao.tasks import set_task, get_task
from app.schemas.task import TaskOutSchema
from app.schemas.user import UserSchema
from app.utils.tasks_pipeline import set_generate_annotation

router = APIRouter(prefix="", tags=["Tasks"])


@router.post("/projects/{project_id}/tasks",
             summary="Create new task for project"
             )
async def add_task(
    project_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> dict[str, int]:
    project = await get_project_db(user, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")
    task_id = await set_task(project)
    await set_generate_annotation(project, user)
    return {"task_id": task_id}


@router.get("/tasks/{task_id}/status",
             summary="Get the status of task"
             )
async def get_status_task(
    task_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> TaskOutSchema:
    try:
        return await get_task(task_id, user)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Access denied")