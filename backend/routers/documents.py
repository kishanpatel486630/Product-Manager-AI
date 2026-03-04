import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models import Document
from schemas import DocumentResponse, DocumentUpdate, AllDocumentsResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Documents"])


@router.get("/{meeting_id}", response_model=AllDocumentsResponse)
async def get_all_documents(meeting_id: str, db: AsyncSession = Depends(get_db)):
    """Get all generated documents for a meeting."""
    query = select(Document).where(Document.meeting_id == meeting_id)
    result = await db.execute(query)
    docs = result.scalars().all()

    response = AllDocumentsResponse(meeting_id=meeting_id)
    for doc in docs:
        if doc.doc_type == "brd":
            response.brd = doc
        elif doc.doc_type == "agile":
            response.agile = doc
        elif doc.doc_type == "competitors":
            response.competitors = doc
        elif doc.doc_type == "roadmap":
            response.roadmap = doc
        elif doc.doc_type == "wireframes":
            response.wireframes = doc
        elif doc.doc_type == "qa_notes":
            response.qa_notes = doc
        elif doc.doc_type == "briefing":
            response.briefing = doc

    return response


@router.get("/{meeting_id}/{doc_type}", response_model=DocumentResponse)
async def get_document(
    meeting_id: str, doc_type: str, db: AsyncSession = Depends(get_db)
):
    """Get a specific document for a meeting."""
    valid_types = ["brd", "agile", "competitors", "roadmap", "wireframes", "qa_notes", "briefing"]
    if doc_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid doc_type. Must be one of: {valid_types}",
        )

    query = select(Document).where(
        Document.meeting_id == meeting_id,
        Document.doc_type == doc_type,
    )
    result = await db.execute(query)
    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=404, detail=f"Document '{doc_type}' not found for this meeting")

    return doc


@router.patch("/{doc_id}", response_model=DocumentResponse)
async def update_document(
    doc_id: str,
    update: DocumentUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a document's content (PM inline editing)."""
    query = select(Document).where(Document.id == doc_id)
    result = await db.execute(query)
    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    doc.content = update.content
    doc.version += 1
    await db.commit()
    await db.refresh(doc)

    return doc
