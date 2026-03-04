"""
QA-Sentinel — Analyze Route
Main analysis endpoint: send a question, get QA analysis.
"""

import uuid
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()


# ─── Request/Response Models ──────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    """Request to analyze a project or question"""
    question: str = Field(
        ...,
        description="Your question or project spec to analyze",
        min_length=5,
        examples=[
            "Analyze this spec: Users can login with email/password. Show error on wrong credentials.",
            "Generate security test cases for a payment endpoint",
            "What test cases do I need for a file upload feature?"
        ]
    )
    project_id: Optional[str] = Field(
        None,
        description="Project ID for RAG context (if project files uploaded)"
    )
    session_id: Optional[str] = Field(
        None,
        description="Session ID for conversation memory"
    )
    max_tokens: Optional[int] = Field(
        2048,
        description="Maximum response length in tokens",
        ge=256,
        le=4096
    )
    temperature: Optional[float] = Field(
        0.7,
        description="Creativity level (0.0 = deterministic, 1.0 = creative)",
        ge=0.0,
        le=1.0
    )
    language: Optional[str] = Field(
        "english",
        description="Response language: english, hindi, gujarati"
    )


class AnalyzeResponse(BaseModel):
    """Analysis result"""
    answer: str
    session_id: str
    project_id: Optional[str] = None
    stats: dict = {}


# ─── Endpoint ─────────────────────────────────────────────────────────

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest):
    """
    🔍 Analyze a project spec, question, or requirement.

    Send any QA-related question and get:
    - Comprehensive test cases organized by category
    - Missing requirement detection
    - Security vulnerability analysis
    - Prioritized recommendations
    - Mentor-style explanations

    Optionally provide a `project_id` for context from uploaded project files.
    """
    from api.main import sentinel, sessions

    if not sentinel:
        raise HTTPException(
            status_code=503,
            detail="QA-Sentinel model not loaded. Please wait for startup."
        )

    # Get or create session
    session_id = request.session_id or str(uuid.uuid4())
    history = sessions.get(session_id, [])

    # Add language instruction if not English
    user_input = request.question
    if request.language and request.language.lower() != "english":
        user_input = f"[Respond in {request.language}]\n\n{user_input}"

    # Generate response
    try:
        response = sentinel.analyze(
            user_input=user_input,
            project_id=request.project_id,
            session_history=history,
            max_new_tokens=request.max_tokens or 2048,
            temperature=request.temperature or 0.7,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

    # Update session history
    history.append({"role": "user", "content": request.question})
    history.append({"role": "assistant", "content": response})
    sessions[session_id] = history[-12:]  # Keep last 6 turns

    # Get response stats
    stats = {}
    try:
        stats = sentinel.formatter.get_response_stats(response)
    except Exception:
        pass

    return AnalyzeResponse(
        answer=response,
        session_id=session_id,
        project_id=request.project_id,
        stats=stats,
    )
