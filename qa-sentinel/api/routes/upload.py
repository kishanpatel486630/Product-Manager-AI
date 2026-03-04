"""
QA-Sentinel — File Upload Route
Upload project files (.md, .txt, .pdf, .docx) for RAG-powered contextual analysis.
"""

import uuid
from typing import List, Optional

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

router = APIRouter()

# Allowed file types
ALLOWED_EXTENSIONS = {".md", ".txt", ".pdf", ".docx", ".doc", ".rst", ".json", ".yaml", ".yml"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


# ─── Response Models ──────────────────────────────────────────────────

class UploadResponse(BaseModel):
    status: str
    project_id: str
    filename: str
    chunks_indexed: int = 0
    word_count: int = 0


class BulkUploadResponse(BaseModel):
    project_id: str
    files_processed: int
    files_failed: int
    results: List[dict]


# ─── Endpoints ────────────────────────────────────────────────────────

@router.post("/upload/{project_id}", response_model=UploadResponse)
async def upload_file(
    project_id: str,
    file: UploadFile = File(..., description="Project file to upload (.md, .txt, .pdf, .docx)")
):
    """
    📁 Upload a project file for RAG-powered analysis.

    Upload project specs, BRDs, user stories, API docs, meeting transcripts,
    or any project documentation. QA-Sentinel will index the content and
    use it as context when answering your questions.

    **Supported formats:** .md, .txt, .pdf, .docx, .json, .yaml

    After uploading, use the `project_id` in /analyze or /chat requests
    to get contextual answers based on your project files.
    """
    from api.main import sentinel

    if not sentinel:
        raise HTTPException(503, "QA-Sentinel not loaded")

    # Validate file extension
    import os
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            400,
            f"Unsupported file type: {ext}. Supported: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    # Read file content
    content_bytes = await file.read()

    # Check file size
    if len(content_bytes) > MAX_FILE_SIZE:
        raise HTTPException(400, f"File too large. Maximum: {MAX_FILE_SIZE // (1024*1024)}MB")

    if len(content_bytes) == 0:
        raise HTTPException(400, "File is empty")

    # Index via sentinel
    result = sentinel.load_project_from_bytes(
        project_id=project_id,
        filename=file.filename or "unknown",
        content_bytes=content_bytes
    )

    if result.get("status") == "error":
        raise HTTPException(400, result.get("message", "Failed to process file"))

    return UploadResponse(
        status="indexed",
        project_id=project_id,
        filename=file.filename or "unknown",
        chunks_indexed=result.get("chunks", 0),
        word_count=result.get("word_count", 0),
    )


@router.post("/upload/{project_id}/bulk", response_model=BulkUploadResponse)
async def upload_multiple_files(
    project_id: str,
    files: List[UploadFile] = File(..., description="Multiple project files")
):
    """
    📦 Upload multiple project files at once.

    Upload an entire project's documentation in one request.
    Each file is independently indexed for RAG retrieval.
    """
    from api.main import sentinel

    if not sentinel:
        raise HTTPException(503, "QA-Sentinel not loaded")

    results = []
    failed = 0

    for file in files:
        try:
            import os
            ext = os.path.splitext(file.filename or "")[1].lower()
            if ext not in ALLOWED_EXTENSIONS:
                results.append({"file": file.filename, "status": "skipped", "reason": f"Unsupported type: {ext}"})
                failed += 1
                continue

            content_bytes = await file.read()
            if len(content_bytes) > MAX_FILE_SIZE or len(content_bytes) == 0:
                results.append({"file": file.filename, "status": "skipped", "reason": "Too large or empty"})
                failed += 1
                continue

            result = sentinel.load_project_from_bytes(
                project_id=project_id,
                filename=file.filename or "unknown",
                content_bytes=content_bytes
            )

            results.append({
                "file": file.filename,
                "status": result.get("status", "unknown"),
                "chunks": result.get("chunks", 0),
            })

        except Exception as e:
            results.append({"file": file.filename, "status": "error", "reason": str(e)})
            failed += 1

    return BulkUploadResponse(
        project_id=project_id,
        files_processed=len(files) - failed,
        files_failed=failed,
        results=results,
    )


@router.post("/upload/{project_id}/text")
async def upload_text(
    project_id: str,
    name: str = "direct_input",
    content: str = ""
):
    """
    📝 Upload raw text content directly (no file needed).

    Useful for pasting specs, requirements, or transcripts directly
    without creating a file first.
    """
    from api.main import sentinel

    if not sentinel:
        raise HTTPException(503, "QA-Sentinel not loaded")

    if not content or len(content.strip()) < 50:
        raise HTTPException(400, "Content too short (minimum 50 characters)")

    result = sentinel.load_project_file(project_id, name, content)

    return {
        "status": "indexed",
        "project_id": project_id,
        "name": name,
        "chunks": result.get("chunks", 0),
        "word_count": len(content.split()),
    }
