from fastapi import APIRouter

from app.schemas.project import ProjectInsertSchema

router = APIRouter(prefix="/projects")


@router.post("/",
             tags=["projects"],
             summary="Create new project"
             )
async def add_project(
    project_in: ProjectInsertSchema,
):
    new_id = await insert_exercise(user.id, exercise_in.name)
    if new_id:
        return {"success": True, "exercise_id": new_id}
    return {"success": False}