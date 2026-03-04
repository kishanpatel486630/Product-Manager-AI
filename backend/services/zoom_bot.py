import httpx
import asyncio
import logging
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

RECALL_BASE_URL = "https://us-east-1.recall.ai/api/v1"


async def join_zoom_meeting(
    meeting_url: str, bot_name: str = "AI Scribe"
) -> dict:
    """Send a bot to join a Zoom meeting via Recall.ai."""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{RECALL_BASE_URL}/bot/",
                headers={"Authorization": f"Token {settings.recall_api_key}"},
                json={
                    "meeting_url": meeting_url,
                    "bot_name": bot_name,
                    "transcription_options": {
                        "provider": "assembly_ai",
                        "language": "en",
                    },
                    "recording_mode": "audio_only",
                },
            )
            response.raise_for_status()
            data = response.json()
            logger.info(f"Bot created with ID: {data.get('id')}")
            return data
    except httpx.HTTPStatusError as e:
        logger.error(f"Recall.ai API error: {e.response.status_code} - {e.response.text}")
        raise
    except Exception as e:
        logger.error(f"Failed to join meeting: {str(e)}")
        raise


async def get_bot_status(bot_id: str) -> dict:
    """Check the status of a bot."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(
            f"{RECALL_BASE_URL}/bot/{bot_id}/",
            headers={"Authorization": f"Token {settings.recall_api_key}"},
        )
        response.raise_for_status()
        return response.json()


async def get_transcript(bot_id: str) -> list:
    """Get the transcript from a completed meeting."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(
            f"{RECALL_BASE_URL}/bot/{bot_id}/transcript/",
            headers={"Authorization": f"Token {settings.recall_api_key}"},
        )
        response.raise_for_status()
        return response.json()


def format_transcript(raw_transcript: list) -> str:
    """Convert raw transcript segments into a readable format with speaker labels."""
    formatted_lines = []
    for segment in raw_transcript:
        speaker = segment.get("speaker", "Unknown Speaker")
        words = segment.get("words", [])
        text = " ".join([w.get("text", "") for w in words]) if isinstance(words, list) else str(words)
        start_time = segment.get("start_time", 0)

        minutes = int(start_time // 60)
        seconds = int(start_time % 60)
        timestamp = f"[{minutes:02d}:{seconds:02d}]"

        formatted_lines.append(f"{timestamp} {speaker}: {text}")

    return "\n".join(formatted_lines)


async def poll_bot_until_done(bot_id: str, poll_interval: int = 30, max_wait: int = 7200) -> str:
    """Poll bot status until meeting ends, then return formatted transcript."""
    elapsed = 0
    while elapsed < max_wait:
        status = await get_bot_status(bot_id)
        bot_status = status.get("status", {})

        if isinstance(bot_status, dict):
            code = bot_status.get("code", "")
        else:
            code = str(bot_status)

        logger.info(f"Bot {bot_id} status: {code}")

        if code in ("done", "fatal"):
            break

        await asyncio.sleep(poll_interval)
        elapsed += poll_interval

    # Fetch transcript
    raw_transcript = await get_transcript(bot_id)
    return format_transcript(raw_transcript)
