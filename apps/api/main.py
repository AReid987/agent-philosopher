from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os

from database.database import engine, Base
from routes import journal_routes, blog_routes, social_routes

# Create database tables
Base.metadata.create_all(bind=engine)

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

# Include routers
app.include_router(journal_routes.router, prefix="/api/journal", tags=["journal"])
app.include_router(blog_routes.router, prefix="/api/blog", tags=["blog"])
app.include_router(social_routes.router, prefix="/api/social", tags=["social"])

@app.get("/")
def read_root():
    return {
        "message": "Welcome to Agent Reid API",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
