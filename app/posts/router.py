from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.posts import schemas, service


router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("", response_model=schemas.PostRead, status_code=status.HTTP_201_CREATED)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db)):
    return service.create_post(db, post)


@router.get("", response_model=list[schemas.PostRead])
def list_posts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return service.get_posts(db, skip=skip, limit=limit)


@router.get("/{post_id}", response_model=schemas.PostRead)
def read_post(post_id: int, db: Session = Depends(get_db)):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    return db_post


@router.put("/{post_id}", response_model=schemas.PostRead)
def update_post(
    post_id: int,
    post: schemas.PostUpdate,
    db: Session = Depends(get_db),
):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    return service.update_post(db, db_post, post)


@router.patch("/{post_id}", response_model=schemas.PostRead)
def patch_post(
    post_id: int,
    post: schemas.PostPatch,
    db: Session = Depends(get_db),
):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    return service.patch_post(db, db_post, post)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Session = Depends(get_db)):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    service.delete_post(db, db_post)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{post_id}/comments",
    response_model=schemas.CommentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(
    post_id: int,
    comment: schemas.CommentCreate,
    db: Session = Depends(get_db),
):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    return service.create_comment(db, post_id, comment)


@router.get("/{post_id}/comments", response_model=list[schemas.CommentRead])
def list_comments(post_id: int, db: Session = Depends(get_db)):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    return service.get_comments(db, post_id)


@router.delete(
    "/{post_id}/comments/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_comment(
    post_id: int,
    comment_id: int,
    db: Session = Depends(get_db),
):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    db_comment = service.get_comment(db, comment_id)
    if db_comment is None or db_comment.post_id != post_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )
    service.delete_comment(db, db_comment)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{post_id}/like", response_model=schemas.LikeRead)
def like_post(post_id: int, db: Session = Depends(get_db)):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    likes_count = service.like_post(db, post_id)
    return schemas.LikeRead(post_id=post_id, likes_count=likes_count)


@router.delete("/{post_id}/like", response_model=schemas.LikeRead)
def unlike_post(post_id: int, db: Session = Depends(get_db)):
    db_post = service.get_post(db, post_id)
    if db_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    likes_count = service.unlike_post(db, post_id)
    return schemas.LikeRead(post_id=post_id, likes_count=likes_count)
