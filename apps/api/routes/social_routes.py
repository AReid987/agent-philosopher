from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime

from database.database import get_db
import models
import schemas

router = APIRouter()

# Mock function for publishing to social media
async def publish_to_social_media(post_id: int, db: Session):
    """Background task to publish post to social media"""
    # Get the post
    post = db.query(models.SocialPost).filter(models.SocialPost.id == post_id).first()
    if not post:
        return
    
    # In a real implementation, this would call the appropriate social media API
    # For now, we'll just update the status and add a mock platform_post_id
    
    try:
        # Simulate API call
        platform_post_id = f"mock_{post.platform.value}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Update post with success info
        post.status = models.SocialPostStatus.PUBLISHED
        post.published_at = datetime.utcnow()
        post.platform_post_id = platform_post_id
        
        # Add mock metrics
        post.metrics = {
            "likes": 0,
            "shares": 0,
            "comments": 0,
            "views": 0
        }
        
        db.commit()
    except Exception as e:
        # Update post with failure info
        post.status = models.SocialPostStatus.FAILED
        db.commit()

@router.post("/posts/", response_model=schemas.SocialPost)
def create_social_post(post: schemas.SocialPostCreate, db: Session = Depends(get_db)):
    """Create a new social media post"""
    # Check if blog post exists if blog_post_id is provided
    if post.blog_post_id:
        blog_post = db.query(models.BlogPost).filter(models.BlogPost.id == post.blog_post_id).first()
        if blog_post is None:
            raise HTTPException(status_code=404, detail="Blog post not found")
    
    # Create new social post
    db_post = models.SocialPost(
        content=post.content,
        platform=post.platform,
        scheduled_time=post.scheduled_time,
        media_urls=post.media_urls,
        blog_post_id=post.blog_post_id,
        status=models.SocialPostStatus.DRAFT
    )
    
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    
    return db_post

@router.get("/posts/", response_model=List[schemas.SocialPost])
def read_social_posts(
    skip: int = 0, 
    limit: int = 10, 
    platform: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get social media posts with optional filtering"""
    query = db.query(models.SocialPost)
    
    # Apply filters
    if platform:
        query = query.filter(models.SocialPost.platform == platform)
    if status:
        query = query.filter(models.SocialPost.status == status)
    
    # Order by created_at (newest first)
    query = query.order_by(models.SocialPost.created_at.desc())
    
    # Apply pagination
    posts = query.offset(skip).limit(limit).all()
    
    return posts

@router.get("/posts/{post_id}", response_model=schemas.SocialPostWithReplies)
def read_social_post(post_id: int, db: Session = Depends(get_db)):
    """Get a specific social media post by ID"""
    post = db.query(models.SocialPost).filter(models.SocialPost.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Social post not found")
    return post

@router.put("/posts/{post_id}", response_model=schemas.SocialPost)
def update_social_post(post_id: int, post_update: schemas.SocialPostUpdate, db: Session = Depends(get_db)):
    """Update a social media post"""
    db_post = db.query(models.SocialPost).filter(models.SocialPost.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="Social post not found")
    
    # Prevent updates to published posts
    if db_post.status == models.SocialPostStatus.PUBLISHED:
        raise HTTPException(status_code=400, detail="Cannot update a published post")
    
    # Update fields
    if post_update.content is not None:
        db_post.content = post_update.content
    if post_update.scheduled_time is not None:
        db_post.scheduled_time = post_update.scheduled_time
    if post_update.status is not None:
        db_post.status = post_update.status
    if post_update.media_urls is not None:
        db_post.media_urls = post_update.media_urls
    
    db.commit()
    db.refresh(db_post)
    
    return db_post

@router.post("/posts/{post_id}/publish", response_model=schemas.SocialPost)
async def publish_social_post(post_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Publish a social media post"""
    db_post = db.query(models.SocialPost).filter(models.SocialPost.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="Social post not found")
    
    # Check if post is already published
    if db_post.status == models.SocialPostStatus.PUBLISHED:
        raise HTTPException(status_code=400, detail="Post is already published")
    
    # Update status to SCHEDULED
    db_post.status = models.SocialPostStatus.SCHEDULED
    db.commit()
    db.refresh(db_post)
    
    # Schedule background task to publish post
    background_tasks.add_task(publish_to_social_media, post_id, db)
    
    return db_post

@router.delete("/posts/{post_id}", response_model=dict)
def delete_social_post(post_id: int, db: Session = Depends(get_db)):
    """Delete a social media post"""
    db_post = db.query(models.SocialPost).filter(models.SocialPost.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="Social post not found")
    
    # Prevent deletion of published posts (in a real app, you might want to allow this with API calls to delete from platforms)
    if db_post.status == models.SocialPostStatus.PUBLISHED:
        raise HTTPException(status_code=400, detail="Cannot delete a published post")
    
    db.delete(db_post)
    db.commit()
    
    return {"message": f"Social post {post_id} deleted"}

@router.post("/replies/", response_model=schemas.SocialPostReply)
def create_social_post_reply(reply: schemas.SocialPostReplyCreate, db: Session = Depends(get_db)):
    """Create a new reply to a social media post"""
    # Check if parent post exists
    parent_post = db.query(models.SocialPost).filter(models.SocialPost.id == reply.parent_post_id).first()
    if parent_post is None:
        raise HTTPException(status_code=404, detail="Parent post not found")
    
    # Create reply
    db_reply = models.SocialPostReply(
        content=reply.content,
        platform=reply.platform,
        platform_post_id=reply.platform_post_id,
        platform_user_id=reply.platform_user_id,
        platform_username=reply.platform_username,
        parent_post_id=reply.parent_post_id
    )
    
    db.add(db_reply)
    db.commit()
    db.refresh(db_reply)
    
    return db_reply

@router.get("/replies/{post_id}", response_model=List[schemas.SocialPostReply])
def read_social_post_replies(post_id: int, db: Session = Depends(get_db)):
    """Get all replies for a social media post"""
    # Check if parent post exists
    parent_post = db.query(models.SocialPost).filter(models.SocialPost.id == post_id).first()
    if parent_post is None:
        raise HTTPException(status_code=404, detail="Parent post not found")
    
    replies = db.query(models.SocialPostReply).filter(
        models.SocialPostReply.parent_post_id == post_id
    ).order_by(models.SocialPostReply.created_at.desc()).all()
    
    return replies
