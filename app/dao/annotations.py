from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.base import connection
from app.db.models import Annotation, TypeAnnotation
from app.schemas.annotation import AnnotationInSchema


@connection
async def set_annotation(session, annotation_in: AnnotationInSchema) -> int:
    res = await session.execute(select(TypeAnnotation).where(TypeAnnotation.name == annotation_in.type))
    type_class = res.scalar_one_or_none()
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