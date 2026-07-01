from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY, JSON
from datetime import datetime

from database.database import Base

# Association table for journal entry tags
journal_entry_tags = Table(
    "journal_entry_tags",
    Base.metadata,
    Column("journal_entry_id", Integer, ForeignKey("journal_entries.id")),
    Column("tag_id", Integer, ForeignKey("tags.id")),
)

class JournalEntry(Base):
    __tablename__ = "journal_entries"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    mood = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tags = relationship("Tag", secondary=journal_entry_tags, back_populates="journal_entries")
    reflections = relationship("JournalReflection", back_populates="journal_entry")

class JournalReflection(Base):
    __tablename__ = "journal_reflections"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    journal_entry_id = Column(Integer, ForeignKey("journal_entries.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    journal_entry = relationship("JournalEntry", back_populates="reflections")

class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    
    # Relationships
    journal_entries = relationship("JournalEntry", secondary=journal_entry_tags, back_populates="tags")
    blog_posts = relationship("BlogPost", secondary="blog_post_tags", back_populates="tags")
