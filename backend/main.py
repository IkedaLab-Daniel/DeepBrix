"""
DeepBrix FastAPI Application
Chess Cognitive Bias Detector
"""
import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from db.database import init_db, close_db
from routers import analysis, profile, chat

# Load environment variables from parent directory
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    print("Starting DeepBrix API...")
    try:
        await init_db()
        print("Database initialized")
    except Exception as e:
        print(f"⚠️  Database connection failed: {e}")
        print("⚠️  Running in NO-DATABASE mode - API will work but data won't persist")
        print("⚠️  Fix Supabase connection to enable full functionality")
    
    yield
    
    # Shutdown
    print("Shutting down DeepBrix API...")
    try:
        await close_db()
    except:
        pass
    print("Database connections closed")


# Create FastAPI app
app = FastAPI(
    title="DeepBrix API",
    description="Chess Cognitive Bias Detector - Analyze chess games to identify cognitive biases",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analysis.router, prefix="/api", tags=["Analysis"])
app.include_router(profile.router, prefix="/api", tags=["Profile"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "DeepBrix API - Chess Cognitive Bias Detector",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for Docker."""
    return {
        "status": "healthy",
        "service": "deepbrix-api"
    }


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", "8000"))
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True if os.getenv("ENVIRONMENT") == "development" else False
    )

# Made with Bob
