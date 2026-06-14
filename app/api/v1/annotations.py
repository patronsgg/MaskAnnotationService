from fastapi import APIRouter, Depends, HTTPException, Query
from starlette import status
from starlette.responses import FileResponse

from app.api.auth import get_current_auth_user
from app.dao.annotations import get_annotations_by_image, get_annotation_by_id
from app.dao.projects import get_project_db
from app.schemas.annotation import AnnotationOutSchema
from app.schemas.user import UserSchema
from app.utils.annotations_export import export_project_annotations

router = APIRouter(prefix="", tags=["Annotations"])


@router.get("/images/{image_id}/annotations",
             summary="Get all annotations for image"
             )
async def get_all_annotations_by_image(
    image_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> list[AnnotationOutSchema]:
    try:
        return await get_annotations_by_image(image_id, user)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Access denied")


@router.get("/annotations/{annotation_id}",
             summary="Get annotation by id"
             )
async def get_annotation(
    annotation_id: int,
    user: UserSchema = Depends(get_current_auth_user)
) -> AnnotationOutSchema:
    try:
        return await get_annotation_by_id(annotation_id, user)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Not found")
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Access denied")


@router.get("/project/{project_id}/annotations/export",
             summary="Export annotations for project"
             )
async def export_annotations(
    project_id: int,
    format_export: str = Query(..., pattern="^(json|coco|yolo|yolo_segmentation|voc)$"),
    user: UserSchema = Depends(get_current_auth_user)
) -> FileResponse:
    project = await get_project_db(user, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Not found")

    file_path, media_type = await export_project_annotations(
        user=user,
        project_id=project_id,
        fmt=format_export
    )
    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename="annotations.zip"
    )
