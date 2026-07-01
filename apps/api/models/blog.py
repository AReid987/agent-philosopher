from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Table, Enum
from sqlalchemy.orm import relationship
import enum
from datetime import datetime

from database.database import Base

# Enum for blog post status
class PostStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

# Association table for blog post tags
blog_post_tags = Table(
    "blog_post_tags",
    Base.metadata,
    Column("blog_post_id", Integer, ForeignKey("blog_posts.id")),
    Column("tag_id", Integer, ForeignKey("tags.id")),
)

class BlogPost(Base):
    __tablename__ = "blog_posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True)
    content = Column(Text, nullable=False)
    excerpt = Column(Text, nullable=True)
    status = Column(Enum(PostStatus), default=PostStatus.DRAFT)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = Column(DateTime, nullable=True)
    
    # Relationships
    tags = relationship("Tag", secondary=blog_post_tags, back_populates="blog_posts")
    comments = relationship("Comment", back_populates="blog_post")

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    author_name = Column(String, nullable=False)
    author_email = Column(String, nullable=True)
    blog_post_id = Column(Integer, ForeignKey("blog_posts.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    blog_post = relationship("BlogPost", back_populates="comments")
