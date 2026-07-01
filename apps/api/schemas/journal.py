from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class TagBase(BaseModel):
    name: str

class TagCreate(TagBase):
    pass

class Tag(TagBase):
    id: int

    class Config:
        orm_mode = True

class JournalReflectionBase(BaseModel):
    content: str

class JournalReflectionCreate(JournalReflectionBase):
    journal_entry_id: int

class JournalReflection(JournalReflectionBase):
    id: int
    journal_entry_id: int
    created_at: datetime

    class Config:
        orm_mode = True

class JournalEntryBase(BaseModel):
    content: str
    mood: Optional[str] = None

class JournalEntryCreate(JournalEntryBase):
    tags: Optional[List[str]] = []

class JournalEntryUpdate(BaseModel):
    content: Optional[str] = None
    mood: Optional[str] = None
    tags: Optional[List[str]] = None

class JournalEntry(JournalEntryBase):
    id: int
    created_at: datetime
    updated_at: datetime
    tags: List[Tag] = []
    reflections: List[JournalReflection] = []

    class Config:
        orm_mode = True

class JournalEntryWithReflection(JournalEntry):
    reflection: Optional[JournalReflection] = None
