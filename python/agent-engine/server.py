import os
import sys
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from python.agent_engine.agent_reid import AgentReid

# Define API models
class UserInput(BaseModel):
    text: str
    user_id: str = "user"

class AgentResponse(BaseModel):
    text: str
    audio_path: Optional[str] = None
    emotion: str
    timestamp: str

class EmotionRequest(BaseModel):
    emotion: str
    intensity: float = 0.5

class TextRequest(BaseModel):
    text: str
    emotion: Optional[str] = None

class JournalEntryRequest(BaseModel):
    content: str
    tags: List[str] = []
    mood: Optional[str] = None

class BlogPostRequest(BaseModel):
    title: str
    content: str
    tags: List[str] = []
    status: str = "draft"

class SocialPostRequest(BaseModel):
    content: str
    platform: str
    scheduled_time: Optional[str] = None
    media: List[str] = []
    reply_to: Optional[str] = None

def create_app(config_path: str = None) -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Args:
        config_path: Path to the agent configuration file
        
    Returns:
        Configured FastAPI application
    """
    # Initialize agent
    agent = AgentReid(config_path=config_path)
    agent.start()
    
    # Create FastAPI app
    app = FastAPI(
        title="Agent Reid API",
        description="API for Agent Reid, an autonomous agent that maintains a journal and blog",
        version="0.1.0",
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, replace with specific origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    @app.get("/")
    def read_root():
        return {
            "message": "Welcome to Agent Reid API",
            "status": "running",
            "version": "0.1.0"
        }
    
    @app.post("/chat", response_model=AgentResponse)
    def chat(user_input: UserInput):
        """Process user input and generate a response."""
        try:
            response = agent.process_user_input(user_input.text, user_input.user_id)
            return response
        except Exception as e:
            logging.error(f"Error processing user input: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/emotion")
    def set_emotion(request: EmotionRequest):
        """Set the agent's emotional state."""
        try:
            agent.emotions.set_emotion(request.emotion, request.intensity)
            return {"status": "success", "message": f"Emotion set to {request.emotion} with intensity {request.intensity}"}
        except Exception as e:
            logging.error(f"Error setting emotion: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/emotion")
    def get_emotion():
        """Get the agent's current emotional state."""
        try:
            emotion = agent.emotions.get_current_emotion()
            return emotion
        except Exception as e:
            logging.error(f"Error getting emotion: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/speak")
    def speak_text(request: TextRequest):
        """Synthesize speech for the given text."""
        try:
            audio_path = agent.interaction.speak_text(request.text, request.emotion)
            if audio_path:
                return {"status": "success", "audio_path": audio_path}
            else:
                return {"status": "error", "message": "Failed to synthesize speech"}
        except Exception as e:
            logging.error(f"Error synthesizing speech: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/journal/entries")
    def create_journal_entry(request: JournalEntryRequest):
        """Create a new journal entry."""
        try:
            result = agent.journal_tool.write_entry(request.content, request.tags, request.mood)
            return {"status": "success", "message": result}
        except Exception as e:
            logging.error(f"Error creating journal entry: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/journal/entries/{date}")
    def get_journal_entries(date: str = None):
        """Get journal entries for a specific date."""
        try:
            entries = agent.journal_tool.read_entry(date)
            return {"status": "success", "entries": entries}
        except Exception as e:
            logging.error(f"Error getting journal entries: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/blog/posts")
    def create_blog_post(request: BlogPostRequest):
        """Create a new blog post."""
        try:
            result = agent.blog_tool.draft_post(request.title, request.content, request.tags, request.status)
            return {"status": "success", "message": result}
        except Exception as e:
            logging.error(f"Error creating blog post: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/blog/posts")
    def get_blog_posts(status: str = None, limit: int = 10):
        """Get blog posts."""
        try:
            posts = agent.blog_tool.list_posts(status, limit)
            return {"status": "success", "posts": posts}
        except Exception as e:
            logging.error(f"Error getting blog posts: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/social/posts")
    def create_social_post(request: SocialPostRequest):
        """Create a new social media post."""
        try:
            result = agent.social_tool.create_post(
                request.content,
                request.platform,
                request.scheduled_time,
                request.media,
                request.reply_to
            )
            return {"status": "success", "message": result}
        except Exception as e:
            logging.error(f"Error creating social post: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/daily-routine")
    def run_daily_routine(background_tasks: BackgroundTasks):
        """Run the agent's daily routine."""
        try:
            # Run in background to avoid blocking the request
            background_tasks.add_task(agent.run_daily_routine)
            return {"status": "success", "message": "Daily routine started"}
        except Exception as e:
            logging.error(f"Error running daily routine: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.on_event("shutdown")
    def shutdown_event():
        """Clean up resources when shutting down."""
        agent.stop()
    
    return app
