"""
QA Analytics service — aggregates test case statistics for dashboards.
"""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from models.test_case import TestCase
from models.qa_project import QAProject
from models.qa_run import QARun


async def get_project_analytics(db: AsyncSession, project_id: str) -> dict:
    """Compute full analytics for a QA project."""
    # Fetch project
    project = await db.get(QAProject, project_id)
    if not project:
        return {}

    # Fetch all test cases
    result = await db.execute(
        select(TestCase).where(TestCase.project_id == project_id)
    )
    cases = result.scalars().all()

    if not cases:
        return {
            "project_id": project_id,
            "project_name": project.name,
            "overall_progress": 0.0,
            "total_cases": 0,
            "passed": 0,
            "failed": 0,
            "blocked": 0,
            "skipped": 0,
            "not_tested": 0,
            "pass_rate": 0.0,
            "by_category": [],
            "by_severity": [],
            "trend": [],
            "risk_level": "unknown",
            "estimated_completion": None,
        }

    total = len(cases)
    status_counts = {"passed": 0, "failed": 0, "blocked": 0, "skipped": 0, "not_tested": 0, "in_progress": 0}
    for c in cases:
        if c.status in status_counts:
            status_counts[c.status] += 1
        else:
            status_counts["not_tested"] += 1

    passed = status_counts["passed"]
    failed = status_counts["failed"]
    blocked = status_counts["blocked"]
    skipped = status_counts["skipped"]
    not_tested = status_counts["not_tested"] + status_counts["in_progress"]

    tested = total - not_tested
    pass_rate = (passed / tested * 100) if tested > 0 else 0.0

    # By category
    cat_stats = {}
    for c in cases:
        cat = c.category
        if cat not in cat_stats:
            cat_stats[cat] = {"category": cat, "total": 0, "passed": 0, "failed": 0, "blocked": 0, "skipped": 0, "not_tested": 0}
        cat_stats[cat]["total"] += 1
        if c.status == "passed":
            cat_stats[cat]["passed"] += 1
        elif c.status == "failed":
            cat_stats[cat]["failed"] += 1
        elif c.status == "blocked":
            cat_stats[cat]["blocked"] += 1
        elif c.status == "skipped":
            cat_stats[cat]["skipped"] += 1
        else:
            cat_stats[cat]["not_tested"] += 1

    by_category = []
    for cat_data in cat_stats.values():
        cat_tested = cat_data["total"] - cat_data["not_tested"]
        cat_data["pass_rate"] = (cat_data["passed"] / cat_tested * 100) if cat_tested > 0 else 0.0
        by_category.append(cat_data)

    # By severity
    sev_stats = {}
    for c in cases:
        sev = c.severity
        if sev not in sev_stats:
            sev_stats[sev] = {"severity": sev, "total": 0, "passed": 0, "failed": 0}
        sev_stats[sev]["total"] += 1
        if c.status == "passed":
            sev_stats[sev]["passed"] += 1
        elif c.status == "failed":
            sev_stats[sev]["failed"] += 1
    by_severity = list(sev_stats.values())

    # Trend from runs
    runs_result = await db.execute(
        select(QARun).where(QARun.project_id == project_id).order_by(QARun.run_date)
    )
    runs = runs_result.scalars().all()

    # Risk level
    if pass_rate >= 95:
        risk_level = "low"
    elif pass_rate >= 80:
        risk_level = "medium"
    elif pass_rate >= 60:
        risk_level = "high"
    else:
        risk_level = "critical"

    # Overall progress (what % of tests have been executed)
    overall_progress = (tested / total * 100) if total > 0 else 0.0

    # Estimated completion
    estimated = None
    if tested > 0 and not_tested > 0:
        # Simple estimate: if user tested X in N days, remaining = not_tested / (tested/days_elapsed)
        estimated = f"~{not_tested} test cases remaining"

    return {
        "project_id": project_id,
        "project_name": project.name,
        "overall_progress": round(overall_progress, 1),
        "total_cases": total,
        "passed": passed,
        "failed": failed,
        "blocked": blocked,
        "skipped": skipped,
        "not_tested": not_tested,
        "pass_rate": round(pass_rate, 1),
        "by_category": by_category,
        "by_severity": by_severity,
        "trend": [
            {
                "id": r.id,
                "project_id": r.project_id,
                "version": r.version,
                "run_date": r.run_date,
                "total_cases": r.total_cases,
                "passed": r.passed,
                "failed": r.failed,
                "blocked": r.blocked,
                "skipped": r.skipped,
                "pass_rate": r.pass_rate,
                "risk_level": r.risk_level,
                "summary": r.summary,
                "created_at": r.created_at,
            }
            for r in runs
        ],
        "risk_level": risk_level,
        "estimated_completion": estimated,
    }


async def update_project_counts(db: AsyncSession, project_id: str):
    """Recalculate and update the project's aggregate test counts."""
    result = await db.execute(
        select(TestCase).where(TestCase.project_id == project_id)
    )
    cases = result.scalars().all()

    project = await db.get(QAProject, project_id)
    if not project:
        return

    total = len(cases)
    passed = sum(1 for c in cases if c.status == "passed")
    failed = sum(1 for c in cases if c.status == "failed")
    blocked = sum(1 for c in cases if c.status == "blocked")
    skipped = sum(1 for c in cases if c.status == "skipped")
    not_tested = total - passed - failed - blocked - skipped

    tested = total - not_tested
    pass_rate = (passed / tested * 100) if tested > 0 else 0.0

    project.total_cases = total
    project.passed = passed
    project.failed = failed
    project.blocked = blocked
    project.skipped = skipped
    project.not_tested = not_tested
    project.pass_rate = round(pass_rate, 1)

    # Auto-update status
    if total == 0:
        project.status = "draft"
    elif not_tested == 0:
        project.status = "completed"
    else:
        project.status = "in_progress"

    await db.flush()
