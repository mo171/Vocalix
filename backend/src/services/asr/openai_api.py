import os
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import httpx

from src.lib.logger import get_logger

logger = get_logger(__name__)


def _response_to_dict(response: object) -> dict:
    if isinstance(response, dict):
        return response
    if hasattr(response, "model_dump"):
        return response.model_dump()
    if hasattr(response, "dict"):
        return response.dict()
    if hasattr(response, "__dict__"):
        return response.__dict__
    raise TypeError(f"Unsupported OpenAI transcription response type: {type(response)!r}")


def _guess_suffix(audio_url: str) -> str:
    parsed = urlparse(audio_url)
    suffix = Path(parsed.path).suffix.lower()
    if suffix in {".wav", ".mp3", ".m4a", ".mp4", ".mpeg", ".mpga", ".webm", ".ogg"}:
        return suffix
    return ".webm"


def _extract_words(payload: dict) -> list[dict]:
    words = []
    for item in payload.get("words") or []:
        word = str(item.get("word", "")).strip()
        if not word:
            continue
        try:
            words.append(
                {
                    "word": word,
                    "start": float(item.get("start", 0.0)),
                    "end": float(item.get("end", 0.0)),
                    "confidence": item.get("confidence"),
                }
            )
        except (TypeError, ValueError):
            continue
    return words


async def transcribe_with_timestamps(audio_url: str) -> dict:
    """
    Transcribe with OpenAI Audio Transcriptions API (Whisper API model).
    Returns transcript + word/segment timestamps.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")

    from openai import AsyncOpenAI

    model = (os.environ.get("WORKBENCH_OPENAI_TRANSCRIBE_MODEL") or "whisper-1").strip()
    language = (os.environ.get("WORKBENCH_OPENAI_LANGUAGE") or "en").strip()

    suffix = _guess_suffix(audio_url)
    tmp_path = None

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(audio_url, timeout=45.0)
            response.raise_for_status()
            audio_bytes = response.content

        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        client = AsyncOpenAI(api_key=api_key)
        with open(tmp_path, "rb") as audio_file:
            transcription = await client.audio.transcriptions.create(
                model=model,
                file=audio_file,
                language=language,
                response_format="verbose_json",
                timestamp_granularities=["word", "segment"],
            )

        payload = _response_to_dict(transcription)
        transcript = str(payload.get("text") or "").strip()
        segments = payload.get("segments") or []
        words = _extract_words(payload)

        logger.info(
            "OpenAI transcription complete",
            extra={
                "audio_url": audio_url,
                "model": model,
                "text_length": len(transcript),
                "word_count": len(words),
            },
        )

        return {
            "text": transcript,
            "segments": segments,
            "words": words,
            "provider": "openai",
            "model": model,
        }

    finally:
        if tmp_path and Path(tmp_path).exists():
            Path(tmp_path).unlink(missing_ok=True)
