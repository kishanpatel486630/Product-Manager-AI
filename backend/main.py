import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from config import get_settings
from database import init_db
from routers import meetings, documents, agents
from routers import qa as qa_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("Starting AI Requirements Dashboard API...")
    await init_db()
    logger.info("Database tables created/verified.")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="AI Requirements Gathering Dashboard API",
    description="Backend API for autonomous meeting analysis and document generation",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(meetings.router, prefix="/meetings")
app.include_router(documents.router, prefix="/documents")
app.include_router(agents.router, prefix="/agents")
app.include_router(qa_router.router, prefix="/qa")

# Serve uploaded files (screenshots)
uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "AI Requirements Dashboard API",
        "version": "1.0.0",
    }


@app.get("/config/status")
async def config_status():
    """Return which API keys are configured (without revealing values)."""
    placeholders = {"sk-your-openai-api-key-here", "your_recall_api_key_here", "your_openai_api_key_here", ""}
    openai_ok = settings.openai_api_key not in placeholders
    recall_ok = settings.recall_api_key not in placeholders
    return {
        "openai_configured": openai_ok,
        "recall_configured": recall_ok,
        "paste_mode_ready": True,               # always ready — falls back to demo mode
        "zoom_bot_ready": openai_ok and recall_ok,
        "demo_mode": not openai_ok,             # true when using mock data
    }


@app.get("/")
async def root():
    return {
        "message": "AI Requirements Gathering Dashboard API",
        "docs": "/docs",
        "health": "/health",
    }
