from __future__ import annotations

import asyncio
import os
from typing import List

import httpx
from openai import OpenAI

from src.lib.logger import get_logger
from src.models.ielts import IELTSListeningExercise

logger = get_logger(__name__)


def _resolve_play_limit() -> int:
    try:
        value = int(os.environ.get("IELTS_AUDIO_PLAY_LIMIT", "3"))
        return max(0, value)
    except (TypeError, ValueError):
        return 3


def _resolve_bool_env(name: str, default: bool) -> bool:
    value = (os.environ.get(name) or "").strip().lower()
    if not value:
        return default
    return value in {"1", "true", "yes", "on"}


LISTENING_AUDIO_PLAY_LIMIT = _resolve_play_limit()
_TTS_PROVIDER = os.environ.get("IELTS_TTS_PROVIDER", "deepgram").strip().lower()
_TTS_TRUST_ENV = _resolve_bool_env("IELTS_TTS_TRUST_ENV", False)

_OPENAI_TTS_MODEL = os.environ.get("IELTS_TTS_MODEL", "gpt-4o-mini-tts")
_OPENAI_TTS_INSTRUCTIONS = (
    "You are narrating an IELTS-style listening conversation. "
    "Speak clearly and naturally. Do not add labels, names, or extra words that are not in the script."
)
_OPENAI_TTS_VOICES = [
    voice.strip()
    for voice in os.environ.get("IELTS_TTS_VOICES", "alloy,aria").split(",")
    if voice.strip()
]
if not _OPENAI_TTS_VOICES:
    _OPENAI_TTS_VOICES = ["alloy", "aria"]

_DEEPGRAM_TTS_MODELS = [
    model.strip()
    for model in os.environ.get(
        "IELTS_DEEPGRAM_MODELS",
        "aura-2-thalia-en,aura-2-orion-en",
    ).split(",")
    if model.strip()
]
if not _DEEPGRAM_TTS_MODELS:
    _DEEPGRAM_TTS_MODELS = ["aura-2-thalia-en", "aura-2-orion-en"]
_DEEPGRAM_TTS_URL = "https://api.deepgram.com/v1/speak"
_DEEPGRAM_TTS_TIMEOUT = 60.0

_openai_tts_client: OpenAI | None = None


def _get_openai_tts_client() -> OpenAI | None:
    global _openai_tts_client
    if _openai_tts_client is not None:
        return _openai_tts_client

    api_key = (os.environ.get("OPENAI_API_KEY") or "").strip()
    if not api_key:
        return None

    _openai_tts_client = OpenAI(
        api_key=api_key,
        http_client=httpx.Client(trust_env=_TTS_TRUST_ENV),
    )
    return _openai_tts_client


def _select_voice(index: int) -> str:
    return _OPENAI_TTS_VOICES[index % len(_OPENAI_TTS_VOICES)]


def _build_voice_map(exercise: IELTSListeningExercise) -> dict[str, str]:
    speaker_ids: list[str] = []
    for speaker in exercise.speakers:
        if speaker.id and speaker.id not in speaker_ids:
            speaker_ids.append(speaker.id)
    for turn in exercise.script:
        if turn.speaker_id and turn.speaker_id not in speaker_ids:
            speaker_ids.append(turn.speaker_id)
    return {
        speaker_id: _select_voice(index)
        for index, speaker_id in enumerate(speaker_ids)
    }


def _select_deepgram_model(index: int) -> str:
    return _DEEPGRAM_TTS_MODELS[index % len(_DEEPGRAM_TTS_MODELS)]


def _build_deepgram_model_map(exercise: IELTSListeningExercise) -> dict[str, str]:
    speaker_ids: list[str] = []
    for speaker in exercise.speakers:
        if speaker.id and speaker.id not in speaker_ids:
            speaker_ids.append(speaker.id)
    for turn in exercise.script:
        if turn.speaker_id and turn.speaker_id not in speaker_ids:
            speaker_ids.append(turn.speaker_id)
    return {
        speaker_id: _select_deepgram_model(index)
        for index, speaker_id in enumerate(speaker_ids)
    }


def _build_turn_instructions(speaker_name: str, speaker_role: str) -> str:
    return (
        f"{_OPENAI_TTS_INSTRUCTIONS} "
        f"You are voicing {speaker_name}, whose role is {speaker_role}. "
        "Keep delivery conversational and distinct from the other speaker."
    )


def _synthesize_turn(client: OpenAI, text: str, voice: str, instructions: str) -> bytes:
    response = client.audio.speech.create(
        model=_OPENAI_TTS_MODEL,
        voice=voice,
        input=text,
        response_format="mp3",
        instructions=instructions,
        speed=1.0,
    )
    return response.content


def _synthesize_turn_deepgram(text: str, model: str) -> bytes:
    api_key = (os.environ.get("DEEPGRAM_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("DEEPGRAM_API_KEY missing")

    response = httpx.post(
        _DEEPGRAM_TTS_URL,
        headers={
            "Authorization": f"Token {api_key}",
            "Content-Type": "application/json",
        },
        params={
            "model": model,
            "encoding": "mp3",
        },
        json={"text": text},
        timeout=_DEEPGRAM_TTS_TIMEOUT,
        trust_env=_TTS_TRUST_ENV,
    )
    response.raise_for_status()
    return response.content


async def _generate_with_openai(exercise: IELTSListeningExercise) -> bytes | None:
    client = _get_openai_tts_client()
    if client is None:
        logger.info("Skipping OpenAI IELTS audio generation (OPENAI_API_KEY missing)")
        return None

    voice_map = _build_voice_map(exercise)
    segments: List[bytes] = []
    for index, turn in enumerate(exercise.script):
        turn_text = (turn.text or "").strip()
        if not turn_text:
            continue

        speaker = next(
            (item for item in exercise.speakers if item.id == turn.speaker_id),
            exercise.speakers[0] if exercise.speakers else None,
        )
        speaker_name = speaker.name if speaker else f"Speaker {index + 1}"
        speaker_role = speaker.role if speaker else "speaker"
        prompt = turn_text.replace("\n", " ").strip()
        voice = voice_map.get(turn.speaker_id) or _select_voice(index)
        instructions = _build_turn_instructions(speaker_name, speaker_role)
        try:
            segment = await asyncio.to_thread(
                _synthesize_turn,
                client,
                prompt,
                voice,
                instructions,
            )
            segments.append(segment)
        except Exception as exc:
            logger.warning(
                "OpenAI IELTS audio generation failed for turn",
                extra={
                    "exercise_id": exercise.id,
                    "turn_index": index,
                    "voice": voice,
                    "error": str(exc),
                },
            )
            return None

    if not segments:
        return None
    return b"".join(segments)


async def _generate_with_deepgram(exercise: IELTSListeningExercise) -> bytes | None:
    if not os.environ.get("DEEPGRAM_API_KEY"):
        logger.info("Skipping Deepgram IELTS audio generation (DEEPGRAM_API_KEY missing)")
        return None

    model_map = _build_deepgram_model_map(exercise)
    segments: List[bytes] = []
    for index, turn in enumerate(exercise.script):
        turn_text = (turn.text or "").strip()
        if not turn_text:
            continue

        prompt = turn_text.replace("\n", " ").strip()
        model = model_map.get(turn.speaker_id) or _select_deepgram_model(index)
        try:
            segment = await asyncio.to_thread(
                _synthesize_turn_deepgram,
                prompt,
                model,
            )
            segments.append(segment)
        except Exception as exc:
            logger.warning(
                "Deepgram IELTS audio generation failed for turn",
                extra={
                    "exercise_id": exercise.id,
                    "turn_index": index,
                    "model": model,
                    "error": str(exc),
                },
            )
            return None

    if not segments:
        return None
    return b"".join(segments)


async def generate_listening_audio(exercise: IELTSListeningExercise) -> bytes | None:
    if not exercise.script:
        return None

    provider = _TTS_PROVIDER
    logger.info(
        "Generating IELTS listening audio",
        extra={"exercise_id": exercise.id, "provider": provider},
    )

    audio_bytes: bytes | None
    selected_provider = provider
    if provider == "deepgram":
        audio_bytes = await _generate_with_deepgram(exercise)
        if audio_bytes is None:
            logger.info(
                "Deepgram audio unavailable, falling back to OpenAI",
                extra={"exercise_id": exercise.id},
            )
            audio_bytes = await _generate_with_openai(exercise)
            selected_provider = "openai"
    elif provider == "openai":
        audio_bytes = await _generate_with_openai(exercise)
    else:
        logger.warning(
            "Unknown IELTS TTS provider configured; defaulting to OpenAI",
            extra={"provider": provider},
        )
        audio_bytes = await _generate_with_openai(exercise)
        selected_provider = "openai"

    if audio_bytes is None:
        return None

    logger.info(
        "IELTS audio generated",
        extra={"exercise_id": exercise.id, "bytes": len(audio_bytes), "provider": selected_provider},
    )
    return audio_bytes
