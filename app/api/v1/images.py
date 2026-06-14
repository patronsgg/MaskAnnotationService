from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from starlette import status
from starlette.responses import FileResponse
from pathlib import Path
from app.api.auth import get_current_auth_user
from app.dao.images import insert_image, get_images, get_image
from app.dao.projects import get_project_db
from app.schemas.image import ImageOutSchema
from app.schemas.user import UserSchema
from app.utils.images import save_image_pair_service

router = APIRouter(prefix="", tags=["Images"])
ALLOWED_MASK_TYPES = ["image/png"]
ALLOWED_IMG_TYPES = ["image/jpeg", "image/png"]

@router.post("/projects/{project_id}/images",
             summary="Upload images in projects"
             )
async def add_images_in_project(
    project_id: int,
    image: UploadFile = File(...),
    mask: UploadFile = File(...),
    user: UserSchema = Depends(get_current_auth_user)
) -> dict[str, int]:
    project = await get_project_db(user, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")

    if image.content_type not in ALLOWED_IMG_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image content_type: {image.content_type}",
        )
    if mask.content_type not in ALLOWED_MASK_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported mask content_type: {mask.content_type}. Use PNG.",
        )
    data = await save_image_pair_service(project, image, mask)
    new_id = await insert_image(project, data)
    return {"image_id": new_id}


@router.get("/projects/{project_id}/images",
             summary="Get images in projects"
             )
async def get_images_by_project(
    project_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> list[ImageOutSchema]:
    project = await get_project_db(user, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")

    return await get_images(project)


@router.get("/images/{image_id}",
             summary="Get current image in projects"
             )
async def get_image_by_project(
    image_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> ImageOutSchema:
    try:
        return await get_image(user, image_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=str(e))
    except PermissionError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not access")


@router.get("/images/{image_id}/file",
             summary="Get image or mask file by image id"
             )
async def get_image_file(
    image_id: int,
    kind: str = Query("image", pattern="^(image|mask)$"),
    user: UserSchema = Depends(get_current_auth_user)
) -> FileResponse:
    image = await get_image(user, image_id)
    file_path = image.image_path if kind == "image" else image.mask_path
    if not Path(file_path).exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    return FileResponse(path=file_path)
