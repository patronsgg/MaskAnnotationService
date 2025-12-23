from collections import defaultdict

import cv2
import numpy as np

from app.api.v1.images import get_images_by_project
from app.dao.annotations import set_annotation
from app.dao.classes import get_classes
from app.dao.images import get_images
from app.dao.projects import get_project_db
from app.schemas.annotation import AnnotationInSchema, Type
from app.schemas.image import ImageOutSchema
from app.schemas.project import ProjectOutSchema
from app.schemas.user import UserSchema


async def __bbox_generator(bgr_label: np.ndarray, objs_colors: dict, image: ImageOutSchema):
    rows, cols, _ = bgr_label.shape
    arr_labels = []

    non_black_mask = np.any(bgr_label != [0, 0, 0], axis=2)

    y_coords, x_coords = np.where(non_black_mask)

    if len(y_coords) == 0:
        return 0

    non_black_pixels = bgr_label[non_black_mask]

    color_tuples = [tuple(pixel) for pixel in non_black_pixels]

    color_groups = defaultdict(list)
    for i, color in enumerate(color_tuples):
        color_groups[color].append((y_coords[i], x_coords[i]))

    for color, coordinates in color_groups.items():
        if color not in objs_colors:
            continue

        class_id, class_name = objs_colors[color]
        coords_array = np.array(coordinates)

        y_coords = coords_array[:, 0]
        x_coords = coords_array[:, 1]

        y_min, y_max = np.min(y_coords), np.max(y_coords)
        x_min, x_max = np.min(x_coords), np.max(x_coords)

        w = x_max - x_min
        h = y_max - y_min

        annotation = AnnotationInSchema(
            image_id=image.id,
            data={"region":
                      {"origin":
                           {"x": int(x_min),
                            "y": int(y_min)},
                       "size":
                           {"width": int(w),
                            "height": int(h)}
                       }
                  },
            type=Type.bbox,
            class_id=class_id
        )
        try:
            annotation_id = await set_annotation(annotation)
            arr_labels.append(annotation)
        except Exception as e:
            pass
    return len(arr_labels)

async def set_generate_annotation(project: ProjectOutSchema, user: UserSchema):
    classes = await get_classes(project)
    objs_colors = dict()
    for x in classes:
        objs_colors[(x.blue, x.green, x.red)] = (x.id, x.name)
    count = 0
    for image in await get_images(project):

        with open(image.mask_path, "rb") as file:
            bgr_label = cv2.imdecode(np.asarray(bytearray(file.read()), dtype=np.uint8), cv2.IMREAD_COLOR)
        count += await __bbox_generator(bgr_label, objs_colors, image)

    return count