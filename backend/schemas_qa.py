from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ── QA Project Schemas ───────────────────────────────────

class QAProjectCreate(BaseModel):
    name: str = Field(..., description="Project name")
    version: str = Field(default="1.0", description="Version")
    description: Optional[str] = None
    meeting_id: Optional[str] = Field(None, description="Link to existing meeting")


class QAProjectResponse(BaseModel):
    id: str
    name: str
    version: str
    description: Optional[str] = None
    meeting_id: Optional[str] = None
    source_filename: Optional[str] = None
    status: str
    total_cases: int
    passed: int
    failed: int
    blocked: int
    skipped: int
    not_tested: int
    pass_rate: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class QAProjectListResponse(BaseModel):
    projects: list[QAProjectResponse]
    total: int


class QAProjectUpdate(BaseModel):
    name: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


# ── Test Case Schemas ────────────────────────────────────

class TestStepItem(BaseModel):
    step_number: int
    action: str
    expected: str


class TestCaseCreate(BaseModel):
    category: str
    title: str
    description: Optional[str] = None
    preconditions: Optional[str] = None
    test_steps: Optional[list[TestStepItem]] = None
    expected_result: Optional[str] = None
    severity: str = "medium"
    priority: str = "p1"


class TestCaseResponse(BaseModel):
    id: str
    project_id: str
    category: str
    tc_number: str
    title: str
    description: Optional[str] = None
    preconditions: Optional[str] = None
    test_steps: Optional[list[dict]] = None
    expected_result: Optional[str] = None
    actual_result: Optional[str] = None
    status: str
    severity: str
    priority: str
    tester_notes: Optional[str] = None
    ai_generated: bool = True
    attachments: list["AttachmentResponse"] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TestCaseUpdate(BaseModel):
    status: Optional[str] = None
    actual_result: Optional[str] = None
    tester_notes: Optional[str] = None
    severity: Optional[str] = None
    priority: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    preconditions: Optional[str] = None
    test_steps: Optional[list[TestStepItem]] = None
    expected_result: Optional[str] = None


class TestCaseBulkUpdate(BaseModel):
    test_case_ids: list[str]
    status: str


class TestCaseListResponse(BaseModel):
    test_cases: list[TestCaseResponse]
    total: int
    by_status: dict[str, int] = {}
    by_category: dict[str, int] = {}


# ── Attachment Schemas ───────────────────────────────────

class AttachmentResponse(BaseModel):
    id: str
    test_case_id: str
    filename: str
    file_url: str
    file_type: str
    caption: Optional[str] = None
    uploaded_at: datetime

    class Config:
        from_attributes = True


# ── QA Run Schemas ───────────────────────────────────────

class QARunResponse(BaseModel):
    id: str
    project_id: str
    version: str
    run_date: datetime
    total_cases: int
    passed: int
    failed: int
    blocked: int
    skipped: int
    pass_rate: float
    risk_level: str
    summary: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ── Analytics Schemas ────────────────────────────────────

class CategoryStats(BaseModel):
    category: str
    total: int
    passed: int
    failed: int
    blocked: int
    skipped: int
    not_tested: int
    pass_rate: float


class SeverityStats(BaseModel):
    severity: str
    total: int
    passed: int
    failed: int


class QAAnalyticsResponse(BaseModel):
    project_id: str
    project_name: str
    overall_progress: float
    total_cases: int
    passed: int
    failed: int
    blocked: int
    skipped: int
    not_tested: int
    pass_rate: float
    by_category: list[CategoryStats]
    by_severity: list[SeverityStats]
    trend: list[QARunResponse] = []
    risk_level: str
    estimated_completion: Optional[str] = None


# ── AI Processing Schemas ────────────────────────────────

class AIGenerateRequest(BaseModel):
    """Request to generate test cases from uploaded content."""
    content: Optional[str] = None  # markdown content directly


class AIGenerateResponse(BaseModel):
    project_id: str
    test_cases_generated: int
    categories: list[str]
    message: str


# ── Export Schema ────────────────────────────────────────

class ExportRequest(BaseModel):
    format: str = Field("markdown", description="markdown, pdf, or docx")
