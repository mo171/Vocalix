import os
import httpx
import tempfile
from src.lib.logger import get_logger

logger = get_logger(__name__)

# Lazy load Whisper model — heavy, load once
_whisper_model = None


def _get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        import whisper
        model_size = os.environ.get("WHISPER_MODEL_SIZE", "large-v3")
        logger.info("Loading Whisper model", extra={"model": model_size})
        _whisper_model = whisper.load_model(model_size)
        logger.info("Whisper model loaded")
    return _whisper_model


async def transcribe_audio(audio_url: str) -> str:
    """
    Download audio from Supabase Storage URL and transcribe with Whisper.
    Returns plain transcript string.

    Used for:
    - Onboarding speaking step
    - Post-session accurate transcription (via Inngest)
    - Workbench recordings
    """
    # Download audio file
    async with httpx.AsyncClient() as client:
        response = await client.get(audio_url, timeout=30.0)
        response.raise_for_status()
        audio_bytes = response.content

    # Write to temp file (Whisper needs a file path)
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        model = _get_whisper_model()
        result = model.transcribe(tmp_path, language="en", fp16=False)
        transcript = result["text"].strip()
        logger.info(
            "Whisper transcription complete",
            extra={"length": len(transcript), "audio_url": audio_url},
        )
        return transcript
    finally:
        os.unlink(tmp_path)


async def transcribe_with_timestamps(audio_url: str) -> dict:
    """
    Returns full Whisper output including word-level timestamps.
    Used for workbench word alignment.

    Returns:
    {
        "text": str,
        "segments": [...],   # Whisper segment objects
        "words": [{"word": str, "start": float, "end": float}]
    }
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(audio_url, timeout=30.0)
        response.raise_for_status()
        audio_bytes = response.content

    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        model = _get_whisper_model()
        result = model.transcribe(
            tmp_path,
            language="en",
            fp16=False,
            word_timestamps=True,
        )

        words = []
        for segment in result.get("segments", []):
            for word_data in segment.get("words", []):
                words.append({
                    "word": word_data["word"].strip(),
                    "start": word_data["start"],
                    "end": word_data["end"],
                })

        return {
            "text": result["text"].strip(),
            "segments": result["segments"],
            "words": words,
        }
    finally:
        os.unlink(tmp_path)