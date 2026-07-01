from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from database.database import get_db
import models
import schemas

router = APIRouter()

@router.post("/entries/", response_model=schemas.JournalEntry)
def create_journal_entry(entry: schemas.JournalEntryCreate, db: Session = Depends(get_db)):
    """Create a new journal entry"""
    # Create new journal entry
    db_entry = models.JournalEntry(
        content=entry.content,
        mood=entry.mood
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    # Add tags
    if entry.tags:
        for tag_name in entry.tags:
            # Check if tag exists
            tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
            if not tag:
                # Create new tag
                tag = models.Tag(name=tag_name)
                db.add(tag)
                db.commit()
                db.refresh(tag)
            
            # Add tag to entry
            db_entry.tags.append(tag)
        
        db.commit()
        db.refresh(db_entry)
    
    return db_entry

@router.get("/entries/", response_model=List[schemas.JournalEntry])
def read_journal_entries(
    skip: int = 0, 
    limit: int = 10, 
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    tag: Optional[str] = None,
    mood: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get journal entries with optional filtering"""
    query = db.query(models.JournalEntry)
    
    # Apply filters
    if start_date:
        query = query.filter(models.JournalEntry.created_at >= start_date)
    if end_date:
        query = query.filter(models.JournalEntry.created_at <= end_date)
    if mood:
        query = query.filter(models.JournalEntry.mood == mood)
    if tag:
        query = query.join(models.JournalEntry.tags).filter(models.Tag.name == tag)
    
    # Order by created_at (newest first)
    query = query.order_by(models.JournalEntry.created_at.desc())
    
    # Apply pagination
    entries = query.offset(skip).limit(limit).all()
    
    return entries

@router.get("/entries/{entry_id}", response_model=schemas.JournalEntry)
def read_journal_entry(entry_id: int, db: Session = Depends(get_db)):
    """Get a specific journal entry by ID"""
    entry = db.query(models.JournalEntry).filter(models.JournalEntry.id == entry_id).first()
    if entry is None:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    return entry

@router.put("/entries/{entry_id}", response_model=schemas.JournalEntry)
def update_journal_entry(entry_id: int, entry_update: schemas.JournalEntryUpdate, db: Session = Depends(get_db)):
    """Update a journal entry"""
    db_entry = db.query(models.JournalEntry).filter(models.JournalEntry.id == entry_id).first()
    if db_entry is None:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    # Update fields
    if entry_update.content is not None:
        db_entry.content = entry_update.content
    if entry_update.mood is not None:
        db_entry.mood = entry_update.mood
    
    # Update tags if provided
    if entry_update.tags is not None:
        # Clear existing tags
        db_entry.tags = []
        
        # Add new tags
        for tag_name in entry_update.tags:
            # Check if tag exists
            tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
            if not tag:
                # Create new tag
                tag = models.Tag(name=tag_name)
                db.add(tag)
                db.commit()
                db.refresh(tag)
            
            # Add tag to entry
            db_entry.tags.append(tag)
    
    db.commit()
    db.refresh(db_entry)
    
    return db_entry

@router.delete("/entries/{entry_id}", response_model=dict)
def delete_journal_entry(entry_id: int, db: Session = Depends(get_db)):
    """Delete a journal entry"""
    db_entry = db.query(models.JournalEntry).filter(models.JournalEntry.id == entry_id).first()
    if db_entry is None:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    db.delete(db_entry)
    db.commit()
    
    return {"message": f"Journal entry {entry_id} deleted"}

@router.post("/reflections/", response_model=schemas.JournalReflection)
def create_journal_reflection(reflection: schemas.JournalReflectionCreate, db: Session = Depends(get_db)):
    """Create a reflection on a journal entry"""
    # Check if journal entry exists
    entry = db.query(models.JournalEntry).filter(models.JournalEntry.id == reflection.journal_entry_id).first()
    if entry is None:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    # Create reflection
    db_reflection = models.JournalReflection(
        content=reflection.content,
        journal_entry_id=reflection.journal_entry_id
    )
    
    db.add(db_reflection)
    db.commit()
    db.refresh(db_reflection)
    
    return db_reflection

@router.get("/reflections/{entry_id}", response_model=List[schemas.JournalReflection])
def read_journal_reflections(entry_id: int, db: Session = Depends(get_db)):
    """Get all reflections for a journal entry"""
    # Check if journal entry exists
    entry = db.query(models.JournalEntry).filter(models.JournalEntry.id == entry_id).first()
    if entry is None:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    reflections = db.query(models.JournalReflection).filter(
        models.JournalReflection.journal_entry_id == entry_id
    ).all()
    
    return reflections

@router.get("/tags/", response_model=List[schemas.Tag])
def read_tags(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all tags"""
    tags = db.query(models.Tag).offset(skip).limit(limit).all()
    return tags
