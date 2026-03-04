from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ── Meeting Schemas ──────────────────────────────────────

class MeetingCreate(BaseModel):
    zoom_meeting_url: str = Field(..., description="Zoom meeting invite URL")
    client_name: str = Field(..., description="Client or company name")
    project_name: str = Field(..., description="Project or product name")
    bot_name: str = Field(default="AI Scribe", description="Name the bot uses in meeting")


class MeetingResponse(BaseModel):
    id: str
    zoom_meeting_url: str
    client_name: str
    project_name: str
    bot_id: Optional[str] = None
    status: str
    duration_minutes: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MeetingStatusResponse(BaseModel):
    id: str
    status: str
    duration_minutes: Optional[int] = None
    transcript_ready: bool = False


class MeetingListResponse(BaseModel):
    meetings: list[MeetingResponse]
    total: int


class MeetingUpdate(BaseModel):
    client_name: Optional[str] = None
    project_name: Optional[str] = None


# ── Document Schemas ─────────────────────────────────────

class DocumentResponse(BaseModel):
    id: str
    meeting_id: str
    doc_type: str
    content: str
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentUpdate(BaseModel):
    content: str


class AllDocumentsResponse(BaseModel):
    meeting_id: str
    brd: Optional[DocumentResponse] = None
    agile: Optional[DocumentResponse] = None
    competitors: Optional[DocumentResponse] = None
    roadmap: Optional[DocumentResponse] = None
    wireframes: Optional[DocumentResponse] = None
    qa_notes: Optional[DocumentResponse] = None
    briefing: Optional[DocumentResponse] = None


# ── Agent Schemas ────────────────────────────────────────

class ProcessRequest(BaseModel):
    transcript: Optional[str] = None  # Optional override, otherwise use stored transcript


class ProcessResponse(BaseModel):
    meeting_id: str
    status: str
    message: str


class AgentProgressResponse(BaseModel):
    meeting_id: str
    orchestrator: str  # pending, running, completed, failed
    requirements: str
    agile: str
    competitors: str
    roadmap: str
    wireframes: str
    qa: str
    overall_progress: int  # 0-100
