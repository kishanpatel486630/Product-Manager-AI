import asyncio
import logging
import json
from openai import AsyncOpenAI
from config import get_settings
from services.agents import (
    ORCHESTRATOR_PROMPT,
    REQUIREMENTS_PROMPT,
    AGILE_PROMPT,
    COMPETITOR_PROMPT,
    ROADMAP_PROMPT,
    WIREFRAME_PROMPT,
    QA_PROMPT,
)

logger = logging.getLogger(__name__)
settings = get_settings()

client = AsyncOpenAI(api_key=settings.openai_api_key)

# In-memory progress tracking
agent_progress: dict[str, dict] = {}


async def run_agent(
    system_prompt: str,
    user_message: str,
    model: str = "gpt-4o",
    temperature: float = 0.3,
    max_tokens: int = 4096,
) -> str:
    """Run a single AI agent with the given prompt."""
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Agent execution failed: {str(e)}")
        raise


def init_progress(meeting_id: str):
    """Initialize progress tracking for a meeting."""
    agent_progress[meeting_id] = {
        "orchestrator": "pending",
        "requirements": "pending",
        "agile": "pending",
        "competitors": "pending",
        "roadmap": "pending",
        "wireframes": "pending",
        "qa": "pending",
    }


def update_progress(meeting_id: str, agent: str, status: str):
    """Update the status of a specific agent."""
    if meeting_id in agent_progress:
        agent_progress[meeting_id][agent] = status


def get_progress(meeting_id: str) -> dict:
    """Get current progress for a meeting."""
    progress = agent_progress.get(meeting_id, {})
    if not progress:
        return {
            "orchestrator": "pending",
            "requirements": "pending",
            "agile": "pending",
            "competitors": "pending",
            "roadmap": "pending",
            "wireframes": "pending",
            "qa": "pending",
            "overall_progress": 0,
        }

    completed = sum(1 for v in progress.values() if v == "completed")
    total = len(progress)
    overall = int((completed / total) * 100) if total > 0 else 0

    return {**progress, "overall_progress": overall}


def is_mock_mode() -> bool:
    """Check if we should use mock mode (no valid OpenAI key)."""
    placeholders = {"sk-your-openai-api-key-here", "your_openai_api_key_here", ""}
    return settings.openai_api_key in placeholders


async def process_meeting(transcript: str, meeting_id: str) -> dict:
    """
    Full multi-agent processing pipeline.
    If OpenAI key is not configured, uses mock data with simulated delays.
    """
    if is_mock_mode():
        logger.info(f"[{meeting_id}] OPENAI_API_KEY not configured — using DEMO mode with mock data")
        from services.mock_data import mock_process_meeting
        return await mock_process_meeting(transcript, meeting_id)

    init_progress(meeting_id)

    # ── Step 1: Orchestrator ──────────────────────────────
    logger.info(f"[{meeting_id}] Running Orchestrator Agent...")
    update_progress(meeting_id, "orchestrator", "running")

    try:
        briefing_json = await run_agent(
            ORCHESTRATOR_PROMPT,
            f"Here is the full meeting transcript:\n{transcript}",
            max_tokens=4096,
        )
        update_progress(meeting_id, "orchestrator", "completed")
        logger.info(f"[{meeting_id}] Orchestrator completed.")
    except Exception as e:
        update_progress(meeting_id, "orchestrator", "failed")
        raise Exception(f"Orchestrator failed: {str(e)}")

    # Extract competitor keywords for competitor agent
    competitor_keywords = ""
    try:
        parsed = json.loads(briefing_json)
        keywords = parsed.get("COMPETITOR_KEYWORDS", {})
        if isinstance(keywords, dict):
            competitor_keywords = ", ".join(
                keywords.get("product_names", []) + keywords.get("companies", [])
            )
        elif isinstance(keywords, list):
            competitor_keywords = ", ".join(str(k) for k in keywords)
    except (json.JSONDecodeError, AttributeError):
        competitor_keywords = ""

    # ── Step 2: Run 5 specialist agents in parallel ───────
    logger.info(f"[{meeting_id}] Running 5 specialist agents in parallel...")

    for agent_name in ["requirements", "agile", "competitors", "roadmap", "wireframes"]:
        update_progress(meeting_id, agent_name, "running")

    async def run_with_tracking(agent_name: str, prompt: str, message: str):
        try:
            result = await run_agent(prompt, message, max_tokens=4096)
            update_progress(meeting_id, agent_name, "completed")
            logger.info(f"[{meeting_id}] {agent_name} agent completed.")
            return result
        except Exception as e:
            update_progress(meeting_id, agent_name, "failed")
            logger.error(f"[{meeting_id}] {agent_name} agent failed: {str(e)}")
            return f"Error generating {agent_name}: {str(e)}"

    results = await asyncio.gather(
        run_with_tracking(
            "requirements",
            REQUIREMENTS_PROMPT,
            f"Meeting briefing JSON: {briefing_json}",
        ),
        run_with_tracking(
            "agile",
            AGILE_PROMPT,
            f"Meeting briefing JSON: {briefing_json}",
        ),
        run_with_tracking(
            "competitors",
            COMPETITOR_PROMPT,
            f"Meeting briefing JSON: {briefing_json}\nAdditional competitor names to research: {competitor_keywords}",
        ),
        run_with_tracking(
            "roadmap",
            ROADMAP_PROMPT,
            f"Meeting briefing JSON: {briefing_json}",
        ),
        run_with_tracking(
            "wireframes",
            WIREFRAME_PROMPT,
            f"Meeting briefing JSON: {briefing_json}",
        ),
    )

    brd, agile, competitors, roadmap, wireframes = results

    # ── Step 3: QA Agent validates consistency ────────────
    logger.info(f"[{meeting_id}] Running QA Agent...")
    update_progress(meeting_id, "qa", "running")

    try:
        qa_notes = await run_agent(
            QA_PROMPT,
            f"BRD:\n{brd}\n\nAgile Plan:\n{agile}\n\nRoadmap:\n{roadmap}",
            max_tokens=4096,
        )
        update_progress(meeting_id, "qa", "completed")
        logger.info(f"[{meeting_id}] QA Agent completed.")
    except Exception as e:
        update_progress(meeting_id, "qa", "failed")
        qa_notes = f"QA validation failed: {str(e)}"

    return {
        "meeting_id": meeting_id,
        "briefing": briefing_json,
        "brd": brd,
        "agile": agile,
        "competitors": competitors,
        "roadmap": roadmap,
        "wireframes": wireframes,
        "qa_notes": qa_notes,
    }
