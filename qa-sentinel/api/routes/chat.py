"""
QA-Sentinel — Chat Route
Interactive chat with session memory for ongoing QA conversations.
"""

import uuid
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()


# ─── Request/Response Models ──────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str = Field(..., description="Message role: user or assistant")
    content: str = Field(..., description="Message content")


class ChatRequest(BaseModel):
    """Send a chat message to QA-Sentinel"""
    message: str = Field(
        ...,
        description="Your message to QA-Sentinel",
        min_length=2
    )
    session_id: Optional[str] = Field(
        None,
        description="Session ID for conversation continuity"
    )
    project_id: Optional[str] = Field(
        None,
        description="Project ID for RAG context"
    )


class ChatResponse(BaseModel):
    """Chat response from QA-Sentinel"""
    reply: str
    session_id: str
    history: List[ChatMessage]
    turn_count: int


# ─── Endpoints ────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    💬 Chat with QA-Sentinel.

    Maintains conversation context across messages using session_id.
    Remembers up to 6 turns (12 messages) for context.

    Use this for:
    - Follow-up questions on previous analysis
    - Iterative test case refinement
    - Interactive Q&A about testing strategies
    """
    from api.main import sentinel, sessions

    if not sentinel:
        raise HTTPException(503, "QA-Sentinel not loaded")

    session_id = request.session_id or str(uuid.uuid4())
    history = sessions.get(session_id, [])

    # Generate response
    try:
        response = sentinel.analyze(
            user_input=request.message,
            project_id=request.project_id,
            session_history=history,
        )
    except Exception as e:
        raise HTTPException(500, f"Chat failed: {str(e)}")

    # Update history
    history.append({"role": "user", "content": request.message})
    history.append({"role": "assistant", "content": response})
    sessions[session_id] = history[-12:]

    return ChatResponse(
        reply=response,
        session_id=session_id,
        history=[ChatMessage(**m) for m in sessions[session_id]],
        turn_count=len(sessions[session_id]) // 2,
    )


@router.get("/chat/{session_id}/history")
async def get_chat_history(session_id: str):
    """Get conversation history for a session"""
    from api.main import sessions

    history = sessions.get(session_id)
    if history is None:
        raise HTTPException(404, "Session not found")

    return {
        "session_id": session_id,
        "messages": history,
        "turn_count": len(history) // 2,
    }


@router.delete("/chat/{session_id}")
async def clear_session(session_id: str):
    """Clear a chat session's memory"""
    from api.main import sessions

    sessions.pop(session_id, None)
    return {"status": "cleared", "session_id": session_id}


@router.get("/chat/sessions")
async def list_sessions():
    """List all active chat sessions"""
    from api.main import sessions

    return {
        "sessions": [
            {
                "session_id": sid,
                "turns": len(history) // 2,
                "last_message": history[-1]["content"][:100] + "..." if history else ""
            }
            for sid, history in sessions.items()
        ],
        "total": len(sessions),
    }
