"""
QA Router — all endpoints for the QA Analysis module.
"""
import os
import uuid
import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import Response
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.qa_project import QAProject
from models.test_case import TestCase
from models.tc_attachment import TCAttachment
from models.qa_run import QARun
from schemas_qa import (
    QAProjectCreate, QAProjectResponse, QAProjectListResponse, QAProjectUpdate,
    TestCaseResponse, TestCaseUpdate, TestCaseListResponse, TestCaseBulkUpdate,
    AttachmentResponse, QARunResponse, QAAnalyticsResponse,
    AIGenerateRequest, AIGenerateResponse, ExportRequest,
)
from services.qa_agent import generate_test_cases_from_content, generate_ai_summary, suggest_additional_test_case
from services.qa_analytics import get_project_analytics, update_project_counts
from services.qa_report_generator import generate_markdown_report, generate_pdf_report, generate_docx_report

logger = logging.getLogger(__name__)
router = APIRouter(tags=["QA"])

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ── QA Projects ──────────────────────────────────────────

@router.get("/projects", response_model=QAProjectListResponse)
async def list_projects(
    skip: int = 0,
    limit: int = 20,
    status: str = None,
    db: AsyncSession = Depends(get_db),
):
    """List all QA projects."""
    query = select(QAProject).order_by(QAProject.created_at.desc())
    if status:
        query = query.where(QAProject.status == status)
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    projects = result.scalars().all()

    count_result = await db.execute(select(func.count(QAProject.id)))
    total = count_result.scalar() or 0

    return QAProjectListResponse(
        projects=[QAProjectResponse.model_validate(p) for p in projects],
        total=total,
    )


@router.post("/projects", response_model=QAProjectResponse, status_code=201)
async def create_project(
    data: QAProjectCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new QA project."""
    project = QAProject(
        name=data.name,
        version=data.version,
        description=data.description,
        meeting_id=data.meeting_id,
        status="draft",
    )
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return QAProjectResponse.model_validate(project)


@router.get("/projects/{project_id}", response_model=QAProjectResponse)
async def get_project(project_id: str, db: AsyncSession = Depends(get_db)):
    """Get a single QA project."""
    project = await db.get(QAProject, project_id)
    if not project:
        raise HTTPException(404, "QA project not found")
    return QAProjectResponse.model_validate(project)


@router.patch("/projects/{project_id}", response_model=QAProjectResponse)
async def update_project(
    project_id: str,
    data: QAProjectUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a QA project."""
    project = await db.get(QAProject, project_id)
    if not project:
        raise HTTPException(404, "QA project not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(project, field, value)

    await db.flush()
    await db.refresh(project)
    return QAProjectResponse.model_validate(project)


@router.delete("/projects/{project_id}", status_code=204)
async def delete_project(project_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a QA project and all its test cases."""
    project = await db.get(QAProject, project_id)
    if not project:
        raise HTTPException(404, "QA project not found")

    # Delete related test cases (cascade should handle, but be explicit)
    result = await db.execute(select(TestCase).where(TestCase.project_id == project_id))
    for tc in result.scalars().all():
        await db.delete(tc)

    result = await db.execute(select(QARun).where(QARun.project_id == project_id))
    for run in result.scalars().all():
        await db.delete(run)

    await db.delete(project)
    await db.flush()


# ── AI Generation ────────────────────────────────────────

@router.post("/projects/{project_id}/generate", response_model=AIGenerateResponse)
async def generate_test_cases(
    project_id: str,
    data: AIGenerateRequest = None,
    db: AsyncSession = Depends(get_db),
):
    """Generate test cases from markdown content using AI."""
    project = await db.get(QAProject, project_id)
    if not project:
        raise HTTPException(404, "QA project not found")

    content = ""
    if data and data.content:
        content = data.content
    elif project.source_content:
        content = project.source_content
    else:
        content = f"Project: {project.name}\nDescription: {project.description or 'General QA testing'}"

    # Generate test cases
    raw_cases = await generate_test_cases_from_content(content)

    # Save to database
    categories_seen = set()
    tc_counter = 1
    for case_data in raw_cases:
        category = case_data.get("category", "e2e")
        categories_seen.add(category)
        prefix = category.upper()[:3]

        tc = TestCase(
            project_id=project_id,
            category=category,
            tc_number=case_data.get("tc_number", f"TC-{prefix}-{tc_counter:03d}"),
            title=case_data.get("title", "Untitled Test Case"),
            description=case_data.get("description"),
            preconditions=case_data.get("preconditions"),
            test_steps=case_data.get("test_steps"),
            expected_result=case_data.get("expected_result"),
            severity=case_data.get("severity", "medium"),
            priority=case_data.get("priority", "p1"),
            status="not_tested",
            ai_generated=1,
        )
        db.add(tc)
        tc_counter += 1

    # Save the source content
    if data and data.content:
        project.source_content = data.content

    await db.flush()
    await update_project_counts(db, project_id)

    return AIGenerateResponse(
        project_id=project_id,
        test_cases_generated=len(raw_cases),
        categories=sorted(categories_seen),
        message=f"Generated {len(raw_cases)} test cases across {len(categories_seen)} categories",
    )


@router.post("/projects/{project_id}/upload-md", response_model=AIGenerateResponse)
async def upload_markdown_and_generate(
    project_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload a .md file and generate test cases from it."""
    project = await db.get(QAProject, project_id)
    if not project:
        raise HTTPException(404, "QA project not found")

    content = await file.read()
    text = content.decode("utf-8")

    project.source_content = text
    project.source_filename = file.filename
    await db.flush()

    # Reuse the generate endpoint logic
    raw_cases = await generate_test_cases_from_content(text)

    categories_seen = set()
    tc_counter = 1
    for case_data in raw_cases:
        category = case_data.get("category", "e2e")
        categories_seen.add(category)
        prefix = category.upper()[:3]

        tc = TestCase(
            project_id=project_id,
            category=category,
            tc_number=case_data.get("tc_number", f"TC-{prefix}-{tc_counter:03d}"),
            title=case_data.get("title", "Untitled"),
            description=case_data.get("description"),
            preconditions=case_data.get("preconditions"),
            test_steps=case_data.get("test_steps"),
            expected_result=case_data.get("expected_result"),
            severity=case_data.get("severity", "medium"),
            priority=case_data.get("priority", "p1"),
            status="not_tested",
            ai_generated=1,
        )
        db.add(tc)
        tc_counter += 1

    await db.flush()
    await update_project_counts(db, project_id)

    return AIGenerateResponse(
        project_id=project_id,
        test_cases_generated=len(raw_cases),
        categories=sorted(categories_seen),
        message=f"Uploaded '{file.filename}' and generated {len(raw_cases)} test cases",
    )


@router.post("/projects/{project_id}/suggest-case", response_model=TestCaseResponse)
async def suggest_test_case(project_id: str, db: AsyncSession = Depends(get_db)):
    """Get an AI-suggested additional test case."""
    project = await db.get(QAProject, project_id)
    if not project:
        raise HTTPException(404, "QA project not found")

    result = await db.execute(select(TestCase).where(TestCase.project_id == project_id))
    existing = result.scalars().all()

    existing_dicts = [{"category": c.category, "title": c.title} for c in existing]
    suggestion = await suggest_additional_test_case(existing_dicts, project.description or project.name)

    if not suggestion:
        raise HTTPException(422, "Could not generate suggestion")

    category = suggestion.get("category", "e2e")
    prefix = category.upper()[:3]
    next_num = len(existing) + 1

    tc = TestCase(
        project_id=project_id,
        category=category,
        tc_number=f"TC-{prefix}-{next_num:03d}",
        title=suggestion.get("title", "AI Suggested Test"),
        description=suggestion.get("description"),
        preconditions=suggestion.get("preconditions"),
        test_steps=suggestion.get("test_steps"),
        expected_result=suggestion.get("expected_result"),
        severity=suggestion.get("severity", "medium"),
        priority=suggestion.get("priority", "p1"),
        status="not_tested",
        ai_generated=1,
    )
    db.add(tc)
    await db.flush()
    await db.refresh(tc)
    await update_project_counts(db, project_id)

    return TestCaseResponse.model_validate(tc)


# ── Test Cases ───────────────────────────────────────────

@router.get("/projects/{project_id}/cases", response_model=TestCaseListResponse)
async def list_test_cases(
    project_id: str,
    category: str = None,
    status: str = None,
    severity: str = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """List test cases with optional filters."""
    query = select(TestCase).where(TestCase.project_id == project_id)
    if category:
        query = query.where(TestCase.category == category)
    if status:
        query = query.where(TestCase.status == status)
    if severity:
        query = query.where(TestCase.severity == severity)

    query = query.order_by(TestCase.tc_number).offset(skip).limit(limit)
    result = await db.execute(query)
    cases = result.scalars().all()

    # Also fetch attachments for each case
    case_responses = []
    for c in cases:
        att_result = await db.execute(
            select(TCAttachment).where(TCAttachment.test_case_id == c.id)
        )
        attachments = att_result.scalars().all()
        tc_resp = TestCaseResponse.model_validate(c)
        tc_resp.attachments = [AttachmentResponse.model_validate(a) for a in attachments]
        tc_resp.ai_generated = bool(c.ai_generated)
        case_responses.append(tc_resp)

    # Status distribution
    all_result = await db.execute(
        select(TestCase).where(TestCase.project_id == project_id)
    )
    all_cases = all_result.scalars().all()
    by_status = {}
    by_category = {}
    for c in all_cases:
        by_status[c.status] = by_status.get(c.status, 0) + 1
        by_category[c.category] = by_category.get(c.category, 0) + 1

    return TestCaseListResponse(
        test_cases=case_responses,
        total=len(all_cases),
        by_status=by_status,
        by_category=by_category,
    )


@router.get("/projects/{project_id}/cases/{case_id}", response_model=TestCaseResponse)
async def get_test_case(
    project_id: str,
    case_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single test case with attachments."""
    tc = await db.get(TestCase, case_id)
    if not tc or tc.project_id != project_id:
        raise HTTPException(404, "Test case not found")

    att_result = await db.execute(
        select(TCAttachment).where(TCAttachment.test_case_id == tc.id)
    )
    attachments = att_result.scalars().all()

    resp = TestCaseResponse.model_validate(tc)
    resp.attachments = [AttachmentResponse.model_validate(a) for a in attachments]
    resp.ai_generated = bool(tc.ai_generated)
    return resp


@router.patch("/projects/{project_id}/cases/{case_id}", response_model=TestCaseResponse)
async def update_test_case(
    project_id: str,
    case_id: str,
    data: TestCaseUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a test case (status, actual result, notes, etc.)."""
    tc = await db.get(TestCase, case_id)
    if not tc or tc.project_id != project_id:
        raise HTTPException(404, "Test case not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "test_steps" and value is not None:
            setattr(tc, field, [s.model_dump() for s in value])
        else:
            setattr(tc, field, value)

    await db.flush()
    await db.refresh(tc)
    await update_project_counts(db, project_id)

    resp = TestCaseResponse.model_validate(tc)
    resp.ai_generated = bool(tc.ai_generated)
    return resp


@router.post("/projects/{project_id}/cases/bulk-update")
async def bulk_update_test_cases(
    project_id: str,
    data: TestCaseBulkUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Bulk update status for multiple test cases."""
    updated = 0
    for case_id in data.test_case_ids:
        tc = await db.get(TestCase, case_id)
        if tc and tc.project_id == project_id:
            tc.status = data.status
            updated += 1

    await db.flush()
    await update_project_counts(db, project_id)

    return {"updated": updated, "status": data.status}


# ── Attachments ──────────────────────────────────────────

@router.post("/projects/{project_id}/cases/{case_id}/attachments", response_model=AttachmentResponse)
async def upload_attachment(
    project_id: str,
    case_id: str,
    file: UploadFile = File(...),
    caption: str = Form(None),
    db: AsyncSession = Depends(get_db),
):
    """Upload a screenshot/file attachment to a test case."""
    tc = await db.get(TestCase, case_id)
    if not tc or tc.project_id != project_id:
        raise HTTPException(404, "Test case not found")

    # Save file
    ext = os.path.splitext(file.filename)[1] if file.filename else ".png"
    unique_name = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    file_url = f"/uploads/{unique_name}"

    attachment = TCAttachment(
        test_case_id=case_id,
        filename=file.filename or unique_name,
        file_url=file_url,
        file_type=file.content_type or "image/png",
        caption=caption,
    )
    db.add(attachment)
    await db.flush()
    await db.refresh(attachment)

    return AttachmentResponse.model_validate(attachment)


@router.delete("/projects/{project_id}/cases/{case_id}/attachments/{attachment_id}", status_code=204)
async def delete_attachment(
    project_id: str,
    case_id: str,
    attachment_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete an attachment."""
    att = await db.get(TCAttachment, attachment_id)
    if not att or att.test_case_id != case_id:
        raise HTTPException(404, "Attachment not found")

    # Remove file from disk
    file_path = os.path.join(UPLOAD_DIR, os.path.basename(att.file_url))
    if os.path.exists(file_path):
        os.remove(file_path)

    await db.delete(att)
    await db.flush()


# ── Analytics ────────────────────────────────────────────

@router.get("/projects/{project_id}/analytics", response_model=QAAnalyticsResponse)
async def get_analytics(project_id: str, db: AsyncSession = Depends(get_db)):
    """Get full analytics for a QA project."""
    analytics = await get_project_analytics(db, project_id)
    if not analytics:
        raise HTTPException(404, "QA project not found")
    return analytics


# ── QA Runs (Snapshots) ─────────────────────────────────

@router.post("/projects/{project_id}/runs", response_model=QARunResponse)
async def create_run_snapshot(project_id: str, db: AsyncSession = Depends(get_db)):
    """Create a snapshot of current test results as a QA run."""
    project = await db.get(QAProject, project_id)
    if not project:
        raise HTTPException(404, "QA project not found")

    await update_project_counts(db, project_id)
    await db.refresh(project)

    # Generate AI summary
    result = await db.execute(select(TestCase).where(TestCase.project_id == project_id))
    cases = result.scalars().all()
    case_dicts = [
        {"tc_number": c.tc_number, "category": c.category, "title": c.title, "status": c.status, "severity": c.severity}
        for c in cases
    ]

    summary = await generate_ai_summary(
        project.name, case_dicts,
        project.total_cases, project.passed, project.failed, project.blocked
    )

    tested = project.total_cases - project.not_tested
    pass_rate = (project.passed / tested * 100) if tested > 0 else 0.0

    if pass_rate >= 95:
        risk = "low"
    elif pass_rate >= 80:
        risk = "medium"
    elif pass_rate >= 60:
        risk = "high"
    else:
        risk = "critical"

    run = QARun(
        project_id=project_id,
        version=project.version,
        total_cases=project.total_cases,
        passed=project.passed,
        failed=project.failed,
        blocked=project.blocked,
        skipped=project.skipped,
        pass_rate=round(pass_rate, 1),
        risk_level=risk,
        summary=summary,
    )
    db.add(run)
    await db.flush()
    await db.refresh(run)

    return QARunResponse.model_validate(run)


@router.get("/projects/{project_id}/runs", response_model=list[QARunResponse])
async def list_runs(project_id: str, db: AsyncSession = Depends(get_db)):
    """List all QA runs for a project."""
    result = await db.execute(
        select(QARun).where(QARun.project_id == project_id).order_by(QARun.run_date.desc())
    )
    runs = result.scalars().all()
    return [QARunResponse.model_validate(r) for r in runs]


# ── Reports / Export ─────────────────────────────────────

@router.get("/projects/{project_id}/export")
async def export_report(
    project_id: str,
    format: str = Query("markdown", pattern="^(markdown|pdf|docx)$"),
    db: AsyncSession = Depends(get_db),
):
    """Export the QA report in the requested format."""
    project = await db.get(QAProject, project_id)
    if not project:
        raise HTTPException(404, "QA project not found")

    analytics = await get_project_analytics(db, project_id)

    result = await db.execute(
        select(TestCase).where(TestCase.project_id == project_id).order_by(TestCase.tc_number)
    )
    cases = result.scalars().all()
    case_dicts = [
        {
            "tc_number": c.tc_number, "category": c.category, "title": c.title,
            "status": c.status, "severity": c.severity, "priority": c.priority,
            "actual_result": c.actual_result, "tester_notes": c.tester_notes,
        }
        for c in cases
    ]

    # Get latest run summary if available
    run_result = await db.execute(
        select(QARun).where(QARun.project_id == project_id).order_by(QARun.run_date.desc()).limit(1)
    )
    latest_run = run_result.scalar_one_or_none()
    summary = latest_run.summary if latest_run else None

    if format == "pdf":
        content = generate_pdf_report(project.name, project.version, analytics, case_dicts, summary)
        return Response(
            content=content,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{project.name}_QA_Report.pdf"'},
        )
    elif format == "docx":
        content = generate_docx_report(project.name, project.version, analytics, case_dicts, summary)
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f'attachment; filename="{project.name}_QA_Report.docx"'},
        )
    else:
        content = generate_markdown_report(project.name, project.version, analytics, case_dicts, summary)
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="{project.name}_QA_Report.md"'},
        )
