"""
QA-Sentinel — FastAPI Server
Main application entry point for the QA-Sentinel API.
"""

import logging
import os
import sys
import uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("qa-sentinel-api")

# ─── Create FastAPI App ───────────────────────────────────────────────

app = FastAPI(
    title="QA-Sentinel API",
    description=(
        "🛡️ QA-Sentinel — AI-powered QA Analysis Engine\n\n"
        "Upload project files, analyze requirements, and generate "
        "comprehensive test cases with mentor-style explanations.\n\n"
        "**Capabilities:**\n"
        "- 🔍 Analyze project specs and generate test cases\n"
        "- 📁 Upload project files for contextual analysis (RAG)\n"
        "- 💬 Interactive chat with session memory\n"
        "- 🧪 Generate tests: UI, API, Security, Performance, E2E\n"
        "- ⚠️ Detect missing requirements and spec gaps\n"
        "- 🌐 Multilingual: English, Hindi, Gujarati"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:5173",
        "http://localhost:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Global State ─────────────────────────────────────────────────────

# Session storage (in-memory — use Redis for production)
sessions: dict = {}

# Model instance (loaded on startup)
sentinel = None


@app.on_event("startup")
async def startup():
    """Load QA-Sentinel model on server startup"""
    global sentinel
    logger.info("🚀 Starting QA-Sentinel API server...")

    try:
        from model.qa_sentinel import QASentinel

        model_path = os.getenv("MODEL_PATH", "model/qa-sentinel-v1/final")
        base_model = os.getenv("BASE_MODEL", "meta-llama/Meta-Llama-3.1-8B-Instruct")

        # Check if fine-tuned model exists
        if Path(model_path).exists():
            logger.info(f"📦 Loading fine-tuned model from: {model_path}")
            sentinel = QASentinel(model_path=model_path, base_model=base_model)
        else:
            logger.info("📦 No fine-tuned model found. Loading base model...")
            sentinel = QASentinel(model_path=None, base_model=base_model)

    except Exception as e:
        logger.warning(f"⚠️ Model loading failed: {e}")
        logger.warning("   Server running in RAG-only mode.")
        # Create sentinel with no model for RAG-only operation
        try:
            from model.qa_sentinel import QASentinel
            sentinel = QASentinel.__new__(QASentinel)
            sentinel.model = None
            sentinel.tokenizer = None
            sentinel.formatter = __import__("model.response_formatter", fromlist=["ResponseFormatter"]).ResponseFormatter()
            sentinel.personality = __import__("model.personality", fromlist=["QASentinelPersonality"]).QASentinelPersonality()
            sentinel.model_path = None
            sentinel.base_model_name = None
            sentinel._init_rag()
        except Exception as rag_err:
            logger.error(f"❌ Even RAG-only mode failed: {rag_err}")
            sentinel = None

    logger.info("✅ QA-Sentinel API server ready!")


# ─── Import and Register Routes ───────────────────────────────────────

from api.routes.analyze import router as analyze_router
from api.routes.chat import router as chat_router
from api.routes.upload import router as upload_router
from api.routes.projects import router as projects_router

app.include_router(analyze_router, prefix="/api", tags=["Analysis"])
app.include_router(chat_router, prefix="/api", tags=["Chat"])
app.include_router(upload_router, prefix="/api", tags=["File Upload"])
app.include_router(projects_router, prefix="/api", tags=["Projects"])


# ─── Health & Root Endpoints ──────────────────────────────────────────

@app.get("/", tags=["System"])
async def root():
    return {
        "name": "QA-Sentinel",
        "version": "1.0.0",
        "description": "AI-powered QA Analysis Engine",
        "docs": "/docs",
    }


@app.get("/health", tags=["System"])
async def health():
    if sentinel:
        return sentinel.health_check()
    return {
        "status": "degraded",
        "model_loaded": False,
        "rag_loaded": False,
        "message": "Model not loaded. Upload files and use RAG-only mode."
    }


# ─── Run with Uvicorn ─────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8001))

    uvicorn.run(
        "api.main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
