import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from database import get_db
from models import Meeting, MeetingStatus, Document
from schemas import (
    MeetingCreate,
    MeetingResponse,
    MeetingStatusResponse,
    MeetingListResponse,
    MeetingUpdate,
    ProcessRequest,
    ProcessResponse,
)
from services.zoom_bot import join_zoom_meeting, get_bot_status, get_transcript, format_transcript
from services.orchestrator import process_meeting

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Meetings"])


@router.post("/start", response_model=MeetingResponse)
async def start_meeting(
    meeting: MeetingCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Start a new meeting — sends bot to join Zoom link, or creates a manual meeting."""
    is_manual = meeting.zoom_meeting_url.startswith("manual://")

    # Create meeting record
    new_meeting = Meeting(
        zoom_meeting_url=meeting.zoom_meeting_url,
        client_name=meeting.client_name,
        project_name=meeting.project_name,
        status=MeetingStatus.IN_PROGRESS.value if is_manual else MeetingStatus.BOT_JOINING.value,
    )
    db.add(new_meeting)
    await db.flush()
    await db.refresh(new_meeting)

    if not is_manual:
        # Try to join the Zoom meeting via Recall.ai
        try:
            from config import get_settings
            settings = get_settings()
            if not settings.recall_api_key or settings.recall_api_key in ("your_recall_api_key_here", ""):
                raise ValueError(
                    "RECALL_API_KEY is not configured. Add your Recall.ai key to backend/.env"
                )
            bot_response = await join_zoom_meeting(
                meeting.zoom_meeting_url, meeting.bot_name
            )
            new_meeting.bot_id = bot_response.get("id")
            new_meeting.status = MeetingStatus.IN_PROGRESS.value
        except ValueError as e:
            logger.error(f"Recall.ai not configured: {str(e)}")
            new_meeting.status = MeetingStatus.FAILED.value
            new_meeting.transcript = f"__error__:{str(e)}"
        except Exception as e:
            logger.error(f"Failed to join meeting: {str(e)}")
            new_meeting.status = MeetingStatus.FAILED.value
            new_meeting.transcript = f"__error__:Recall.ai API rejected the request — {str(e)}"

    await db.commit()
    await db.refresh(new_meeting)

    return new_meeting


@router.get("/history", response_model=MeetingListResponse)
async def get_meeting_history(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """List all past meetings."""
    query = select(Meeting).order_by(desc(Meeting.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    meetings = result.scalars().all()

    count_query = select(Meeting)
    count_result = await db.execute(count_query)
    total = len(count_result.scalars().all())

    return MeetingListResponse(meetings=meetings, total=total)


@router.get("/{meeting_id}", response_model=MeetingResponse)
async def get_meeting(meeting_id: str, db: AsyncSession = Depends(get_db)):
    """Get meeting details by ID."""
    query = select(Meeting).where(Meeting.id == meeting_id)
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


@router.patch("/{meeting_id}", response_model=MeetingResponse)
async def update_meeting(
    meeting_id: str,
    data: MeetingUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update meeting client name or project name."""
    query = select(Meeting).where(Meeting.id == meeting_id)
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(meeting, field, value)
    await db.commit()
    await db.refresh(meeting)
    return meeting


@router.delete("/{meeting_id}", status_code=204)
async def delete_meeting(
    meeting_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete a meeting and all its documents."""
    query = select(Meeting).where(Meeting.id == meeting_id)
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    # Delete associated documents
    from models import Document
    docs_q = await db.execute(select(Document).where(Document.meeting_id == meeting_id))
    for doc in docs_q.scalars().all():
        await db.delete(doc)
    await db.delete(meeting)
    await db.commit()


@router.get("/{meeting_id}/status", response_model=MeetingStatusResponse)
async def get_meeting_status(meeting_id: str, db: AsyncSession = Depends(get_db)):
    """Check meeting/bot status."""
    query = select(Meeting).where(Meeting.id == meeting_id)
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    # If bot is active, check its real-time status
    if meeting.bot_id and meeting.status in [
        MeetingStatus.BOT_JOINING.value,
        MeetingStatus.IN_PROGRESS.value,
    ]:
        try:
            bot_status = await get_bot_status(meeting.bot_id)
            status_code = bot_status.get("status", {})
            if isinstance(status_code, dict):
                status_code = status_code.get("code", "unknown")

            if status_code == "done":
                meeting.status = MeetingStatus.TRANSCRIBING.value
                await db.commit()
        except Exception as e:
            logger.warning(f"Failed to check bot status: {str(e)}")

    return MeetingStatusResponse(
        id=meeting.id,
        status=meeting.status,
        duration_minutes=meeting.duration_minutes,
        transcript_ready=meeting.transcript is not None and len(meeting.transcript) > 0,
    )


async def _process_meeting_background(meeting_id: str, db_url: str):
    """Background task to process meeting through AI agents."""
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession as AS
    from sqlalchemy.orm import sessionmaker

    engine = create_async_engine(db_url)
    async_session = sessionmaker(engine, class_=AS, expire_on_commit=False)

    async with async_session() as session:
        query = select(Meeting).where(Meeting.id == meeting_id)
        result = await session.execute(query)
        meeting = result.scalar_one_or_none()

        if not meeting or not meeting.transcript:
            return

        meeting.status = MeetingStatus.PROCESSING.value
        await session.commit()

        try:
            # Run all AI agents
            docs = await process_meeting(meeting.transcript, meeting_id)

            # Save each document
            doc_types = ["briefing", "brd", "agile", "competitors", "roadmap", "wireframes", "qa_notes"]
            for doc_type in doc_types:
                content = docs.get(doc_type, "")
                if content:
                    doc = Document(
                        meeting_id=meeting_id,
                        doc_type=doc_type,
                        content=content,
                    )
                    session.add(doc)

            meeting.status = MeetingStatus.COMPLETED.value
            await session.commit()
            logger.info(f"Meeting {meeting_id} processed successfully.")
        except Exception as e:
            meeting.status = MeetingStatus.FAILED.value
            await session.commit()
            logger.error(f"Meeting {meeting_id} processing failed: {str(e)}")

    await engine.dispose()


@router.post("/{meeting_id}/process", response_model=ProcessResponse)
async def trigger_processing(
    meeting_id: str,
    request: ProcessRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Trigger AI agent processing for a meeting."""
    query = select(Meeting).where(Meeting.id == meeting_id)
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    # If transcript provided in request, use that; otherwise fetch from bot
    if request.transcript:
        meeting.transcript = request.transcript
    elif not meeting.transcript:
        # Try to fetch transcript from Recall.ai
        if meeting.bot_id:
            try:
                raw_transcript = await get_transcript(meeting.bot_id)
                meeting.transcript = format_transcript(raw_transcript)
            except Exception as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"No transcript available. Fetch failed: {str(e)}",
                )
        else:
            raise HTTPException(
                status_code=400,
                detail="No transcript available. Provide transcript in request body.",
            )

    meeting.status = MeetingStatus.PROCESSING.value
    await db.commit()

    # Run processing in background
    from config import get_settings
    settings = get_settings()
    background_tasks.add_task(
        _process_meeting_background, meeting_id, settings.database_url
    )

    return ProcessResponse(
        meeting_id=meeting_id,
        status="processing",
        message="AI agents are now processing the transcript. Check progress at /meetings/{id}/status",
    )


@router.post("/{meeting_id}/upload-transcript", response_model=ProcessResponse)
async def upload_transcript(
    meeting_id: str,
    request: ProcessRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Upload a transcript directly and trigger processing (for testing without Zoom)."""
    query = select(Meeting).where(Meeting.id == meeting_id)
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    if not request.transcript:
        raise HTTPException(status_code=400, detail="Transcript content is required")

    meeting.transcript = request.transcript
    meeting.status = MeetingStatus.PROCESSING.value
    await db.commit()

    from config import get_settings
    settings = get_settings()
    background_tasks.add_task(
        _process_meeting_background, meeting_id, settings.database_url
    )

    return ProcessResponse(
        meeting_id=meeting_id,
        status="processing",
        message="Transcript uploaded. AI agents are now processing.",
    )
