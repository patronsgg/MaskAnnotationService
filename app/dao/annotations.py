from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.base import connection
from app.db.models import Annotation, TypeAnnotation, Image, Project
from app.schemas.annotation import AnnotationInSchema, AnnotationOutSchema
from app.schemas.user import UserSchema


@connection
async def set_annotation(session: AsyncSession, annotation_in: AnnotationInSchema) -> int:
    res = await session.execute(select(TypeAnnotation).where(TypeAnnotation.name == annotation_in.type))
    type_class = res.scalar_one_or_none()
    if not type_class:
        raise ValueError
    annotation = Annotation(image_id=annotation_in.image_id,
                            data=annotation_in.data,
                            type_id=type_class.id,
                            class_id=annotation_in.class_id,
                            created_at=datetime.now(timezone.utc))
    session.add(annotation)
    try:
        await session.flush()
        new_id = annotation.id
        await session.commit()
        return new_id
    except IntegrityError:
        await session.rollback()
        raise


@connection
async def get_annotations_by_image(session: AsyncSession, image_id: int, user: UserSchema) -> list[AnnotationOutSchema]:
    res = await session.execute(select(Image)
                                .where(Image.id == image_id)
                                .options(selectinload(Image.annotations_by_image),
                                         selectinload(Image.project_owner)
                                         .selectinload(Project.user_owner)))

    image = res.scalar_one_or_none()
    if not image:
        raise ValueError("Not found")
    if image.project_owner.user_id != user.id:
        raise PermissionError("Access denied")

    return [AnnotationOutSchema(
        id=x.id,
        image_id=x.image_id,
        data=x.data,
        type_id=x.type_id,
        class_id=x.class_id,
        created_at=x.created_at
    )
        for x in image.annotations_by_image]


@connection
async def get_annotation_by_id(session: AsyncSession, annotation_id: int, user: UserSchema) -> AnnotationOutSchema:
    res = await session.execute(select(Annotation)
                                .where(Annotation.id == annotation_id)
                                .options(selectinload(Annotation.image)
                                         .selectinload(Image.project_owner)
                                         .selectinload(Project.user_owner)))

    annotation = res.scalar_one_or_none()
    if not annotation:
        raise ValueError("Not found")
    if annotation.image.project_owner.user_id != user.id:
        raise PermissionError("Access denied")

    return AnnotationOutSchema(
        id=annotation.id,
        image_id=annotation.image_id,
        data=annotation.data,
        type_id=annotation.type_id,
        class_id=annotation.class_id,
        created_at=annotation.created_at
    )