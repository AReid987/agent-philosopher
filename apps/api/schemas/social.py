from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class SocialPlatformEnum(str, Enum):
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    MASTODON = "mastodon"

class SocialPostStatusEnum(str, Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"

class SocialPostReplyBase(BaseModel):
    content: str
    platform_user_id: str
    platform_username: str

class SocialPostReplyCreate(SocialPostReplyBase):
    platform: SocialPlatformEnum
    platform_post_id: Optional[str] = None
    parent_post_id: int

class SocialPostReply(SocialPostReplyBase):
    id: int
    platform: SocialPlatformEnum
    platform_post_id: Optional[str] = None
    parent_post_id: int
    created_at: datetime

    class Config:
        orm_mode = True

class SocialPostBase(BaseModel):
    content: str
    platform: SocialPlatformEnum
    scheduled_time: Optional[datetime] = None
    media_urls: Optional[List[str]] = None
    blog_post_id: Optional[int] = None

class SocialPostCreate(SocialPostBase):
    pass

class SocialPostUpdate(BaseModel):
    content: Optional[str] = None
    scheduled_time: Optional[datetime] = None
    status: Optional[SocialPostStatusEnum] = None
    media_urls: Optional[List[str]] = None

class SocialPost(SocialPostBase):
    id: int
    status: SocialPostStatusEnum
    platform_post_id: Optional[str] = None
    published_at: Optional[datetime] = None
    metrics: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class SocialPostWithReplies(SocialPost):
    replies: List[SocialPostReply] = []
