"""
QA-Sentinel — Server Launcher
Start the FastAPI server for QA-Sentinel.
"""

import os
import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))


def print_banner():
    print("""
╔══════════════════════════════════════════════════════╗
║                 🛡️  QA-Sentinel                      ║
║              API Server Starting...                  ║
╚══════════════════════════════════════════════════════╝
    """)


def main():
    parser = argparse.ArgumentParser(description="QA-Sentinel API Server")
    parser.add_argument("--host", default=os.getenv("API_HOST", "0.0.0.0"),
                        help="Host to bind to (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=int(os.getenv("API_PORT", "8001")),
                        help="Port to bind to (default: 8001)")
    parser.add_argument("--reload", action="store_true",
                        help="Enable auto-reload for development")
    parser.add_argument("--workers", type=int, default=1,
                        help="Number of worker processes (default: 1)")
    parser.add_argument("--log-level", default="info",
                        choices=["debug", "info", "warning", "error"],
                        help="Log level (default: info)")

    args = parser.parse_args()

    print_banner()
    print(f"  Host: {args.host}")
    print(f"  Port: {args.port}")
    print(f"  Reload: {args.reload}")
    print(f"  Workers: {args.workers}")
    print(f"  Log level: {args.log_level}")
    print()

    # Load environment variables from .env if present
    env_file = PROJECT_ROOT / ".env"
    if env_file.exists():
        print("📄 Loading .env file...")
        from dotenv import load_dotenv
        load_dotenv(env_file)

    # Check for model availability
    model_path = os.getenv("MODEL_PATH", str(PROJECT_ROOT / "models" / "qa-sentinel-final"))
    if Path(model_path).exists():
        print(f"✅ Fine-tuned model found: {model_path}")
    else:
        print(f"⚠️  No fine-tuned model at: {model_path}")
        print("   Server will try base model or RAG-only mode")

    print(f"\n🚀 Starting server at http://{args.host}:{args.port}")
    print(f"   API docs: http://localhost:{args.port}/docs")
    print(f"   Health: http://localhost:{args.port}/health\n")

    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        workers=args.workers,
        log_level=args.log_level,
    )


if __name__ == "__main__":
    main()
