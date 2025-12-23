from sqlalchemy import Integer, ForeignKey, TIMESTAMP, JSON, Table, Column, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base


projects_classes_table = Table(
    "projects_classes",
    Base.metadata,
    Column("project_id", ForeignKey("projects.id"), primary_key=True),
    Column("class_id", ForeignKey("classes.id"), primary_key=True),
)


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]

    all_projects: Mapped[list["Project"]] = relationship(
        back_populates="user_owner"
    )


class Project(Base):
    __tablename__ = 'projects'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str]
    description: Mapped[str]
    local_path: Mapped[str]
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id))
    created_at = mapped_column(DateTime(timezone=True))

    user_owner: Mapped["User"] = relationship(
        back_populates="all_projects"
    )
    tasks: Mapped["Task"] = relationship(
        back_populates="project_owner"
    )
    classes_in_project: Mapped[list["Class"]] = relationship(
        secondary=projects_classes_table, back_populates="all_project_used"
    )
    images_in_project: Mapped[list["Image"]] = relationship(
        back_populates="project_owner"
    )


class Task(Base):
    __tablename__ = 'tasks'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey(Project.id))
    status: Mapped[bool]
    created_at = mapped_column(DateTime(timezone=True))


    project_owner: Mapped[Project] = relationship(
        back_populates="tasks"
    )


class Image(Base):
    __tablename__ = 'images'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    image_path: Mapped[str]
    mask_path: Mapped[str]
    project_id: Mapped[int] = mapped_column(ForeignKey(Project.id))
    created_at = mapped_column(DateTime(timezone=True))


    project_owner: Mapped[Project] = relationship(
        back_populates="images_in_project"
    )
    annotations_by_image: Mapped[list["Annotation"]] = relationship(
        back_populates="image"
    )


class Annotation(Base):
    __tablename__ = 'annotations'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    image_id: Mapped[int] = mapped_column(ForeignKey(Image.id))
    data = mapped_column(JSON)
    type_id: Mapped[int] = mapped_column(ForeignKey("Types_annotation.id"))
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    created_at = mapped_column(DateTime(timezone=True))


    class_annotation: Mapped["Class"] = relationship(
        back_populates="all_annotations"
    )
    image: Mapped["Image"] = relationship(
        back_populates="annotations_by_image"
    )


class TypeAnnotation(Base):
    __tablename__ = 'Types_annotation'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str]


class Class(Base):
    __tablename__ = 'classes'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str]
    red: Mapped[int]
    green: Mapped[int]
    blue: Mapped[int]

    all_annotations: Mapped[list[Annotation]] = relationship(
        back_populates="class_annotation"
    )
    all_project_used: Mapped[list[Project]] = relationship(
        secondary=projects_classes_table, back_populates="classes_in_project"
    )


