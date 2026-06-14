import shutil
import uuid
from fastapi import UploadFile, HTTPException
from pathlib import Path
from starlette import status
from app.schemas.project import ProjectOutSchema


def _safe_ext(upload: UploadFile, default: str) -> str:
    if upload.filename and "." in upload.filename:
        return "." + upload.filename.rsplit(".", 1)[-1].lower()
    return default


def _copy_uploadfile_to_path(upload: UploadFile, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("wb") as f:
        upload.file.seek(0)
        shutil.copyfileobj(upload.file, f, length=1024 * 1024)


async def save_image_pair_service(
    project_data: ProjectOutSchema,
    image: UploadFile,
    mask: UploadFile,
) -> dict[str, str]:

    pair_id = uuid.uuid4().hex
    img_ext = _safe_ext(image, default=".jpg")
    mask_ext = _safe_ext(mask, default=".png")

    base_dir = Path(project_data.local_path)
    images_dir = base_dir / "images"
    masks_dir = base_dir / "masks"

    image_path = images_dir / f"{pair_id}{img_ext}"
    mask_path = masks_dir / f"{pair_id}{mask_ext}"

    try:
        _copy_uploadfile_to_path(image, image_path)
        _copy_uploadfile_to_path(mask, mask_path)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save files: {e}",
        )

    return {
        "image_path": str(image_path),
        "mask_path": str(mask_path)
    }