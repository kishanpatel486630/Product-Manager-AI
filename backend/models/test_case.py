import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, Integer, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
import enum


class TestStatus(str, enum.Enum):
    NOT_TESTED = "not_tested"
    PASSED = "passed"
    FAILED = "failed"
    BLOCKED = "blocked"
    SKIPPED = "skipped"
    IN_PROGRESS = "in_progress"


class Severity(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Priority(str, enum.Enum):
    P0 = "p0"
    P1 = "p1"
    P2 = "p2"
    P3 = "p3"


class TestCategory(str, enum.Enum):
    UI = "ui"
    API = "api"
    E2E = "e2e"
    WORKFLOW = "workflow"
    PERFORMANCE = "performance"
    SECURITY = "security"
    INTEGRATION = "integration"
    REGRESSION = "regression"


class TestCase(Base):
    __tablename__ = "test_cases"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("qa_projects.id", ondelete="CASCADE"),
        nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    tc_number: Mapped[str] = mapped_column(String(20), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    preconditions: Mapped[str | None] = mapped_column(Text, nullable=True)
    test_steps: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    expected_result: Mapped[str | None] = mapped_column(Text, nullable=True)
    actual_result: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), default=TestStatus.NOT_TESTED.value
    )
    severity: Mapped[str] = mapped_column(
        String(20), default=Severity.MEDIUM.value
    )
    priority: Mapped[str] = mapped_column(
        String(10), default=Priority.P1.value
    )
    tester_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_generated: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
