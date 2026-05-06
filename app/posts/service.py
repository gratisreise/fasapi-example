from sqlalchemy import desc, func, select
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


def create_comment(
    db: Session,
    post_id: int,
    comment: schemas.CommentCreate,
) -> models.Comment:
    db_comment = models.Comment(post_id=post_id, **comment.model_dump())
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


def get_comments(db: Session, post_id: int) -> list[models.Comment]:
    statement = (
        select(models.Comment)
        .where(models.Comment.post_id == post_id)
        .order_by(models.Comment.id)
    )
    return list(db.scalars(statement))


def get_comment(db: Session, comment_id: int) -> models.Comment | None:
    return db.get(models.Comment, comment_id)


def delete_comment(db: Session, db_comment: models.Comment) -> None:
    db.delete(db_comment)
    db.commit()


def like_post(db: Session, post_id: int) -> int:
    db.add(models.Like(post_id=post_id))
    db.commit()
    return get_likes_count(db, post_id)


def unlike_post(db: Session, post_id: int) -> int:
    statement = (
        select(models.Like)
        .where(models.Like.post_id == post_id)
        .order_by(desc(models.Like.id))
        .limit(1)
    )
    db_like = db.scalar(statement)
    if db_like is not None:
        db.delete(db_like)
        db.commit()
    return get_likes_count(db, post_id)


def get_likes_count(db: Session, post_id: int) -> int:
    statement = select(func.count()).select_from(models.Like).where(
        models.Like.post_id == post_id,
    )
    return db.scalar(statement) or 0
