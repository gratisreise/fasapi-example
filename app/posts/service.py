from sqlalchemy import select
from sqlalchemy.orm import Session

from app.posts import models, schemas


def create_post(db: Session, post: schemas.PostCreate) -> models.Post:
    db_post = models.Post(**post.model_dump())
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


def get_posts(db: Session, skip: int = 0, limit: int = 100) -> list[models.Post]:
    statement = select(models.Post).offset(skip).limit(limit).order_by(models.Post.id)
    return list(db.scalars(statement))


def get_post(db: Session, post_id: int) -> models.Post | None:
    return db.get(models.Post, post_id)


def update_post(
    db: Session,
    db_post: models.Post,
    post: schemas.PostUpdate,
) -> models.Post:
    for field, value in post.model_dump().items():
        setattr(db_post, field, value)
    db.commit()
    db.refresh(db_post)
    return db_post


def patch_post(
    db: Session,
    db_post: models.Post,
    post: schemas.PostPatch,
) -> models.Post:
    for field, value in post.model_dump(exclude_unset=True).items():
        setattr(db_post, field, value)
    db.commit()
    db.refresh(db_post)
    return db_post


def delete_post(db: Session, db_post: models.Post) -> None:
    db.delete(db_post)
    db.commit()

