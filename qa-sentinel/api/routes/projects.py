"""
QA-Sentinel — Projects Route
Manage indexed projects (list, get info, delete).
"""

from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()


# ─── Response Models ──────────────────────────────────────────────────

class ProjectInfo(BaseModel):
    project_id: str
    chunks: int
    files: List[str]
    file_count: int


class ProjectListResponse(BaseModel):
    projects: List[str]
    total: int


# ─── Endpoints ────────────────────────────────────────────────────────

@router.get("/projects", response_model=ProjectListResponse)
async def list_projects():
    """
    📂 List all indexed projects.

    Returns a list of all project IDs that have files indexed for RAG.
    """
    from api.main import sentinel

    if not sentinel:
        raise HTTPException(503, "QA-Sentinel not loaded")

    projects = sentinel.list_projects()
    return ProjectListResponse(projects=projects, total=len(projects))


@router.get("/projects/{project_id}", response_model=ProjectInfo)
async def get_project(project_id: str):
    """
    📊 Get detailed info about an indexed project.

    Returns: number of indexed chunks, list of source files, etc.
    """
    from api.main import sentinel

    if not sentinel:
        raise HTTPException(503, "QA-Sentinel not loaded")

    info = sentinel.get_project_info(project_id)
    if info.get("status") == "error":
        raise HTTPException(400, info.get("message", "Failed to get project info"))

    return ProjectInfo(**info)


@router.delete("/projects/{project_id}")
async def delete_project(project_id: str):
    """
    🗑️ Delete all indexed data for a project.

    Removes all vector embeddings and file chunks for the project.
    This action is irreversible.
    """
    from api.main import sentinel

    if not sentinel:
        raise HTTPException(503, "QA-Sentinel not loaded")

    success = sentinel.rag.delete_project(project_id) if sentinel.rag else False

    if not success:
        raise HTTPException(400, f"Failed to delete project: {project_id}")

    return {"status": "deleted", "project_id": project_id}


@router.post("/projects/{project_id}/query")
async def query_project_context(project_id: str, query: str, top_k: int = 5):
    """
    🔍 Search project files for relevant context.

    Useful for testing RAG retrieval — see what context chunks
    are retrieved for a given query before running full analysis.
    """
    from api.main import sentinel

    if not sentinel or not sentinel.rag:
        raise HTTPException(503, "RAG system not available")

    results = sentinel.rag.retrieve(project_id, query, top_k=top_k)

    return {
        "project_id": project_id,
        "query": query,
        "results": results,
        "total_chunks": len(results),
    }
