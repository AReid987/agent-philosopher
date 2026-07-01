from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Table, Enum, JSON
from sqlalchemy.orm import relationship
import enum
from datetime import datetime

from database.database import Base

# Enum for social post status
class SocialPostStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"

# Enum for social platforms
class SocialPlatform(str, enum.Enum):
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    MASTODON = "mastodon"

class SocialPost(Base):
    __tablename__ = "social_posts"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    platform = Column(Enum(SocialPlatform), nullable=False)
    status = Column(Enum(SocialPostStatus), default=SocialPostStatus.DRAFT)
    scheduled_time = Column(DateTime, nullable=True)
    published_at = Column(DateTime, nullable=True)
    platform_post_id = Column(String, nullable=True)
    media_urls = Column(JSON, nullable=True)  # Store as JSON array
    metrics = Column(JSON, nullable=True)  # Store engagement metrics as JSON
    blog_post_id = Column(Integer, ForeignKey("blog_posts.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    replies = relationship("SocialPostReply", back_populates="parent_post")

class SocialPostReply(Base):
    __tablename__ = "social_post_replies"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    platform = Column(Enum(SocialPlatform), nullable=False)
    platform_post_id = Column(String, nullable=True)
    platform_user_id = Column(String, nullable=False)
    platform_username = Column(String, nullable=False)
    parent_post_id = Column(Integer, ForeignKey("social_posts.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    parent_post = relationship("SocialPost", back_populates="replies")
