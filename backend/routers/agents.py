import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models import Meeting, Document
from schemas import AgentProgressResponse
from services.orchestrator import get_progress

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Agents"])


@router.get("/{meeting_id}/progress", response_model=AgentProgressResponse)
async def get_agent_progress(meeting_id: str):
    """Get real-time progress of AI agents for a meeting."""
    progress = get_progress(meeting_id)
    return AgentProgressResponse(
        meeting_id=meeting_id,
        orchestrator=progress.get("orchestrator", "pending"),
        requirements=progress.get("requirements", "pending"),
        agile=progress.get("agile", "pending"),
        competitors=progress.get("competitors", "pending"),
        roadmap=progress.get("roadmap", "pending"),
        wireframes=progress.get("wireframes", "pending"),
        qa=progress.get("qa", "pending"),
        overall_progress=progress.get("overall_progress", 0),
    )
