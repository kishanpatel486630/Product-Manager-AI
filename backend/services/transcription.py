import logging
from openai import AsyncOpenAI
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

client = AsyncOpenAI(api_key=settings.openai_api_key)


async def transcribe_audio_file(audio_file_path: str) -> str:
    """Transcribe an audio file using OpenAI Whisper API."""
    try:
        with open(audio_file_path, "rb") as audio_file:
            transcript = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="verbose_json",
                timestamp_granularities=["segment"],
            )

        # Format segments with timestamps
        formatted_lines = []
        if hasattr(transcript, "segments") and transcript.segments:
            for segment in transcript.segments:
                start = segment.get("start", 0)
                minutes = int(start // 60)
                seconds = int(start % 60)
                text = segment.get("text", "").strip()
                formatted_lines.append(f"[{minutes:02d}:{seconds:02d}] {text}")
        else:
            formatted_lines.append(transcript.text)

        return "\n".join(formatted_lines)

    except Exception as e:
        logger.error(f"Transcription failed: {str(e)}")
        raise


async def transcribe_from_url(audio_url: str) -> str:
    """Download audio from URL and transcribe it."""
    import httpx
    import tempfile
    import os

    try:
        async with httpx.AsyncClient() as http_client:
            response = await http_client.get(audio_url)
            response.raise_for_status()

        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tmp.write(response.content)
            tmp_path = tmp.name

        transcript = await transcribe_audio_file(tmp_path)
        os.unlink(tmp_path)
        return transcript

    except Exception as e:
        logger.error(f"URL transcription failed: {str(e)}")
        raise
