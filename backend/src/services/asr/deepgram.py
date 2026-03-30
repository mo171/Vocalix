import json
import os
from typing import Any

from deepgram import DeepgramClient, PrerecordedOptions, LiveOptions
from src.lib.logger import get_logger

logger = get_logger(__name__)

_client: DeepgramClient | None = None


def get_deepgram_client() -> DeepgramClient:
    global _client
    if _client is None:
        api_key = os.environ.get("DEEPGRAM_API_KEY")
        if not api_key:
            raise RuntimeError("DEEPGRAM_API_KEY is not set")
        _client = DeepgramClient(api_key=api_key)
        logger.info("Deepgram client initialised")
    return _client


def _response_to_dict(response: Any) -> dict:
    if isinstance(response, dict):
        return response
    if hasattr(response, "to_dict"):
        return response.to_dict()
    if hasattr(response, "model_dump"):
        return response.model_dump()
    if hasattr(response, "json"):
        raw = response.json()
        return json.loads(raw) if isinstance(raw, str) else raw
    if hasattr(response, "__dict__"):
        return response.__dict__
    raise TypeError(f"Unsupported Deepgram response type: {type(response)!r}")


def _extract_alternative(payload: dict) -> dict:
    try:
        return payload["results"]["channels"][0]["alternatives"][0]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("Deepgram response missing transcript alternative") from exc


def _extract_words(alternative: dict) -> list[dict]:
    words = []
    for word in alternative.get("words") or []:
        try:
            words.append({
                "word": str(word.get("word", "")).strip(),
                "start": float(word.get("start", 0.0)),
                "end": float(word.get("end", 0.0)),
                "confidence": word.get("confidence"),
                "punctuated_word": word.get("punctuated_word"),
            })
        except (TypeError, ValueError):
            continue
    return [word for word in words if word["word"]]


async def transcribe_url(audio_url: str) -> dict:
    """
    Transcribe audio from a URL using Deepgram Nova (low latency).
    Returns full Deepgram response dict.

    Used for:
    - Quick transcript while VAPI session is active
    - Fallback when Whisper is too slow
    """
    client = get_deepgram_client()

    options = PrerecordedOptions(
        model="nova-2",
        language="en-IN",      # Indian English model
        smart_format=True,
        punctuate=True,
        utterances=True,
        diarize=False,
    )

    response = await client.listen.asyncrest.v("1").transcribe_url(
        {"url": audio_url},
        options,
    )
    payload = _response_to_dict(response)
    alternative = _extract_alternative(payload)

    transcript = (alternative.get("transcript") or "").strip()

    logger.info(
        "Deepgram transcription complete",
        extra={"length": len(transcript), "audio_url": audio_url},
    )
    return {
        "transcript": transcript,
        "words": _extract_words(alternative),
        "raw": payload,
    }


async def transcribe_audio(audio_url: str) -> str:
    """
    Compatibility helper for ASR callers that only need text.
    """
    result = await transcribe_url(audio_url)
    return result["transcript"]


async def transcribe_with_timestamps(audio_url: str) -> dict:
    """
    Compatibility helper matching the old Whisper contract.
    Returns transcript plus word timestamps.
    """
    result = await transcribe_url(audio_url)
    payload = result["raw"]
    return {
        "text": result["transcript"],
        "segments": payload.get("results", {}).get("utterances", []) or [],
        "words": result.get("words", []),
    }


def get_live_options() -> LiveOptions:
    """
    LiveOptions for VAPI real-time streaming.
    VAPI handles the WebRTC layer — these options
    configure Deepgram's end of the stream.
    """
    return LiveOptions(
        model="nova-2",
        language="en-IN",
        smart_format=True,
        punctuate=True,
        interim_results=True,
        utterance_end_ms=1000,
        vad_events=True,
    )
