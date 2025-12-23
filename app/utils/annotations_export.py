import json
import os
import shutil
import zipfile
from datetime import datetime
import cv2
from app.dao.annotations import get_annotations_by_image
from app.dao.classes import get_classes
from app.dao.images import get_images
from app.dao.projects import get_project_db
from app.schemas.user import UserSchema
from pathlib import Path


def get_image_size_cv2(image_path):
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Не удалось загрузить изображение: {image_path}")
    height, width = img.shape[:2]
    return width, height


async def export_project_annotations(user: UserSchema, project_id: int, fmt: str) -> tuple[str, str]:
    project = await get_project_db(user, project_id)
    images = await get_images(project)

    base_dir = Path(project.local_path) / "exports"
    if not os.path.exists(base_dir):
        os.mkdir(base_dir)

    path_to_file = base_dir / f"export_{fmt.lower()}_{datetime.now().strftime('%Y-%m-%d')}.zip"
    if fmt.lower() == "json":
        export_path = base_dir / "JSON"
        export_path.mkdir(parents=True, exist_ok=True)

        count = 0
        for image in images:
            annotations = await get_annotations_by_image(image.id, user)
            with open(export_path / f"{count}.json", "w") as f:
                json_data = [
                    {
                    "id": x.id,
                    "class_id": x.class_id,
                    "region": x.data["region"]
                    }
                    for x in annotations]
                json.dump(json_data, f, indent=4)
            count += 1

    elif fmt.lower() == "coco":
        export_path = base_dir / "COCO"
        export_path_images = export_path / "images"
        export_path_images.mkdir(parents=True, exist_ok=True)

        info = {"name": project.name,
                "description": project.description,
                "year": datetime.now().year,
                "author": user.username,
                "date_created": datetime.now().strftime("%Y-%m-%d")}

        images_to_out, annotations_to_out, count, count_annotation = [], [], 0, 0
        for image in images:
            width, height = get_image_size_cv2(image.image_path)
            shutil.copy(Path(image.image_path), export_path_images / Path(image.image_path).name)
            data_temp = {"id": count,
                         "file_name": Path(image.image_path).name,
                         "width": width,
                         "height": height,
                         "date_captured": datetime.now().strftime("%Y-%m-%d")}
            images_to_out.append(data_temp)

            annotations = await get_annotations_by_image(image.id, user)
            for annotation in annotations:
                coords = annotation.data["region"]["origin"]
                size = annotation.data["region"]["size"]
                data_temp = {"id": count_annotation,
                             "image_id": count,
                             "category_id": annotation.class_id,
                             "bbox": [coords["x"], coords["y"], size["width"], size["height"]],
                             "area": size["width"] * size["height"],
                             "iscrowd": 0}
                annotations_to_out.append(data_temp)
                count_annotation += 1

            count += 1
        categories = []
        for class_project in await get_classes(project):
            data_temp = {"id": class_project.id,
                         "name": class_project.name}
            categories.append(data_temp)

        to_out = {"info": info,
                  "images": images_to_out,
                  "annotations": annotations_to_out,
                  "categories": categories}

        with open(export_path / "annotations.json", "w") as f:
            json.dump(to_out, f, indent=4)
    elif fmt.lower() == "yolo":
        export_path = base_dir / "YOLO"
        export_image_path = export_path / "images" / "train"
        export_labels_path = export_path / "labels" / "train"
        export_image_path.mkdir(parents=True, exist_ok=True)
        export_labels_path.mkdir(parents=True, exist_ok=True)

        mapping_class = dict()
        with open(export_path / f"data.yaml", "w") as f:
            f.writelines("train: images/train\n\n")
            classes, count_id = [], 0
            for class_project in await get_classes(project):
                mapping_class[class_project.id] = count_id
                classes.append(f"  - {class_project.name}\n")
                count_id += 1
            f.writelines(f"nc: {len(classes)}\n")
            f.writelines(f"names:\n")
            f.writelines("".join(classes))

        count = 0
        for image in images:
            width, height = get_image_size_cv2(image.image_path)
            filename = Path(image.image_path).name
            shutil.copy(image.image_path, export_image_path / f"img_{count}{filename[filename.find('.'):]}")
            annotations = await get_annotations_by_image(image.id, user)
            with open(export_labels_path / f"img_{count}.txt", "w") as f:
                for annotation in annotations:
                    coords = annotation.data["region"]["origin"]
                    size = annotation.data["region"]["size"]
                    x = (coords["x"] + size["width"] / 2) / width
                    y = (coords["y"] + size["height"] / 2) / height
                    width_annotation = size["width"] / width
                    height_annotation = size["height"] / height
                    f.write(f"{mapping_class[annotation.class_id]} {x} {y} {width_annotation} {height_annotation}\n")

            count += 1

    else:
        raise ValueError("Format invalid")

    with zipfile.ZipFile(path_to_file, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file in export_path.rglob("*"):
            if file.is_file():
                zipf.write(
                    file,
                    arcname=file.relative_to(export_path)
                )


    return str(path_to_file), "application/zip"