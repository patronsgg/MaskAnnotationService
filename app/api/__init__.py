from fastapi import APIRouter

from app.api.v1.projects import router as project_router
from app.api.v1.images import router as images_router
from app.api.v1.classes import router as classes_router
from app.api.v1.tasks import router as tasks_router
from app.api.v1.annotations import router as annotations_router
from app.api.auth import router as auth_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(project_router)
router.include_router(images_router)
router.include_router(classes_router)
router.include_router(tasks_router)
router.include_router(annotations_router)