from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

from schemas.journal import Tag

class PostStatusEnum(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

class CommentBase(BaseModel):
    content: str
    author_name: str
    author_email: Optional[str] = None

class CommentCreate(CommentBase):
    blog_post_id: int

class Comment(CommentBase):
    id: int
    blog_post_id: int
    created_at: datetime

    class Config:
        orm_mode = True

class BlogPostBase(BaseModel):
    title: str
    content: str
    excerpt: Optional[str] = None

class BlogPostCreate(BlogPostBase):
    tags: Optional[List[str]] = []
    status: PostStatusEnum = PostStatusEnum.DRAFT

class BlogPostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    excerpt: Optional[str] = None
    tags: Optional[List[str]] = None
    status: Optional[PostStatusEnum] = None

class BlogPost(BlogPostBase):
    id: int
    slug: str
    status: PostStatusEnum
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None
    tags: List[Tag] = []

    class Config:
        orm_mode = True

class BlogPostWithComments(BlogPost):
    comments: List[Comment] = []
