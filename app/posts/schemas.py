from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)
    published: bool = True


class PostCreate(PostBase):
    pass


class PostUpdate(PostBase):
    pass


class PostPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, min_length=1)
    published: bool | None = None


class PostRead(PostBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    likes_count: int
    created_at: datetime
    updated_at: datetime


class CommentBase(BaseModel):
    author: str = Field(default="Anonymous", min_length=1, max_length=100)
    content: str = Field(min_length=1)


class CommentCreate(CommentBase):
    pass


class CommentRead(CommentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    created_at: datetime
    updated_at: datetime


class LikeRead(BaseModel):
    post_id: int
    likes_count: int
