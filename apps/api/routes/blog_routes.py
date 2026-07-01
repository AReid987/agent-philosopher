from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import re

from database.database import get_db
import models
import schemas

router = APIRouter()

def slugify(title: str) -> str:
    """Generate a URL-friendly slug from the title"""
    # Convert to lowercase
    slug = title.lower()
    # Replace spaces with hyphens
    slug = re.sub(r'\s+', '-', slug)
    # Remove special characters
    slug = re.sub(r'[^a-z0-9-]', '', slug)
    # Remove multiple hyphens
    slug = re.sub(r'-+', '-', slug)
    # Remove leading/trailing hyphens
    slug = slug.strip('-')
    
    return slug

@router.post("/posts/", response_model=schemas.BlogPost)
def create_blog_post(post: schemas.BlogPostCreate, db: Session = Depends(get_db)):
    """Create a new blog post"""
    # Generate slug from title
    slug = slugify(post.title)
    
    # Check if slug already exists
    existing_post = db.query(models.BlogPost).filter(models.BlogPost.slug == slug).first()
    if existing_post:
        # Append timestamp to make slug unique
        slug = f"{slug}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # Create excerpt if not provided
    excerpt = post.excerpt
    if not excerpt and post.content:
        # Use first 150 characters of content as excerpt
        excerpt = post.content[:150] + "..." if len(post.content) > 150 else post.content
    
    # Create new blog post
    db_post = models.BlogPost(
        title=post.title,
        slug=slug,
        content=post.content,
        excerpt=excerpt,
        status=post.status
    )
    
    # Set published_at if status is PUBLISHED
    if post.status == schemas.PostStatusEnum.PUBLISHED:
        db_post.published_at = datetime.utcnow()
    
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    
    # Add tags
    if post.tags:
        for tag_name in post.tags:
            # Check if tag exists
            tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
            if not tag:
                # Create new tag
                tag = models.Tag(name=tag_name)
                db.add(tag)
                db.commit()
                db.refresh(tag)
            
            # Add tag to post
            db_post.tags.append(tag)
        
        db.commit()
        db.refresh(db_post)
    
    return db_post

@router.get("/posts/", response_model=List[schemas.BlogPost])
def read_blog_posts(
    skip: int = 0, 
    limit: int = 10, 
    status: Optional[str] = None,
    tag: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get blog posts with optional filtering"""
    query = db.query(models.BlogPost)
    
    # Apply filters
    if status:
        query = query.filter(models.BlogPost.status == status)
    if tag:
        query = query.join(models.BlogPost.tags).filter(models.Tag.name == tag)
    
    # Order by created_at (newest first)
    query = query.order_by(models.BlogPost.created_at.desc())
    
    # Apply pagination
    posts = query.offset(skip).limit(limit).all()
    
    return posts

@router.get("/posts/{slug}", response_model=schemas.BlogPostWithComments)
def read_blog_post(slug: str, db: Session = Depends(get_db)):
    """Get a specific blog post by slug"""
    post = db.query(models.BlogPost).filter(models.BlogPost.slug == slug).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Blog post not found")
    return post

@router.put("/posts/{post_id}", response_model=schemas.BlogPost)
def update_blog_post(post_id: int, post_update: schemas.BlogPostUpdate, db: Session = Depends(get_db)):
    """Update a blog post"""
    db_post = db.query(models.BlogPost).filter(models.BlogPost.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="Blog post not found")
    
    # Update fields
    if post_update.title is not None:
        db_post.title = post_update.title
        # Update slug if title changes
        db_post.slug = slugify(post_update.title)
        
        # Check if slug already exists
        existing_post = db.query(models.BlogPost).filter(
            models.BlogPost.slug == db_post.slug,
            models.BlogPost.id != post_id
        ).first()
        if existing_post:
            # Append timestamp to make slug unique
            db_post.slug = f"{db_post.slug}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    if post_update.content is not None:
        db_post.content = post_update.content
    
    if post_update.excerpt is not None:
        db_post.excerpt = post_update.excerpt
    elif post_update.content is not None:
        # Update excerpt based on new content
        db_post.excerpt = post_update.content[:150] + "..." if len(post_update.content) > 150 else post_update.content
    
    if post_update.status is not None:
        old_status = db_post.status
        db_post.status = post_update.status
        
        # Set published_at if status changes to PUBLISHED
        if old_status != schemas.PostStatusEnum.PUBLISHED and post_update.status == schemas.PostStatusEnum.PUBLISHED:
            db_post.published_at = datetime.utcnow()
    
    # Update tags if provided
    if post_update.tags is not None:
        # Clear existing tags
        db_post.tags = []
        
        # Add new tags
        for tag_name in post_update.tags:
            # Check if tag exists
            tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
            if not tag:
                # Create new tag
                tag = models.Tag(name=tag_name)
                db.add(tag)
                db.commit()
                db.refresh(tag)
            
            # Add tag to post
            db_post.tags.append(tag)
    
    db.commit()
    db.refresh(db_post)
    
    return db_post

@router.delete("/posts/{post_id}", response_model=dict)
def delete_blog_post(post_id: int, db: Session = Depends(get_db)):
    """Delete a blog post"""
    db_post = db.query(models.BlogPost).filter(models.BlogPost.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="Blog post not found")
    
    db.delete(db_post)
    db.commit()
    
    return {"message": f"Blog post {post_id} deleted"}

@router.post("/comments/", response_model=schemas.Comment)
def create_comment(comment: schemas.CommentCreate, db: Session = Depends(get_db)):
    """Create a new comment on a blog post"""
    # Check if blog post exists
    post = db.query(models.BlogPost).filter(models.BlogPost.id == comment.blog_post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Blog post not found")
    
    # Create comment
    db_comment = models.Comment(
        content=comment.content,
        author_name=comment.author_name,
        author_email=comment.author_email,
        blog_post_id=comment.blog_post_id
    )
    
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    
    return db_comment

@router.get("/comments/{post_id}", response_model=List[schemas.Comment])
def read_comments(post_id: int, db: Session = Depends(get_db)):
    """Get all comments for a blog post"""
    # Check if blog post exists
    post = db.query(models.BlogPost).filter(models.BlogPost.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Blog post not found")
    
    comments = db.query(models.Comment).filter(
        models.Comment.blog_post_id == post_id
    ).order_by(models.Comment.created_at.desc()).all()
    
    return comments
