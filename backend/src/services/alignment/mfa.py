"""
Alignment service.

Default path is pip-only (ASR timestamps). Optional legacy MFA path can be
enabled for migration comparison via env flags.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

import httpx

from src.lib.logger import get_logger
from src.services.scoring.backend_selector import should_use_legacy_acoustic

logger = get_logger(__name__)

MFA_ACOUSTIC_MODEL = "english_us_arpa"
MFA_DICTIONARY = "english_us_arpa"


async def align_audio(
    audio_url: str,
    transcript: str,
) -> list[dict]:
    """
    Align audio and transcript to word-level timings.

    Default: ASR timestamp alignment (pip-only).
    Optional: legacy MFA alignment when explicitly enabled.
    """
    if should_use_legacy_acoustic():
        try:
            alignments = await _align_audio_with_mfa(audio_url=audio_url, transcript=transcript)
            logger.info("Legacy MFA alignment complete", extra={"word_count": len(alignments)})
            return alignments
        except Exception as exc:
            logger.warning("Legacy MFA alignment failed, using ASR fallback", extra={"error": str(exc)})

    alignments = await _asr_alignment(audio_url=audio_url, transcript=transcript)
    if alignments:
        return alignments
    return _dummy_alignment(transcript)


async def _asr_alignment(audio_url: str, transcript: str) -> list[dict]:
    from src.services.asr.deepgram import transcribe_with_timestamps

    try:
        result = await transcribe_with_timestamps(audio_url)
        alignments = []
        for word in result.get("words", []):
            alignments.append(
                {
                    "word": word.get("word", ""),
                    "start_ms": int(float(word.get("start", 0.0)) * 1000),
                    "end_ms": int(float(word.get("end", 0.0)) * 1000),
                    "phonemes": [],
                    "confidence": word.get("confidence"),
                }
            )
        alignments = [item for item in alignments if item.get("word")]
        logger.info("ASR timestamp alignment complete", extra={"word_count": len(alignments)})
        return alignments
    except Exception as exc:
        logger.error("ASR alignment failed", extra={"error": str(exc)})
        return []


async def _align_audio_with_mfa(
    audio_url: str,
    transcript: str,
) -> list[dict]:
    tmp_dir = tempfile.mkdtemp()

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(audio_url, timeout=30.0)
            response.raise_for_status()
            audio_bytes = response.content

        audio_path = Path(tmp_dir) / "input.wav"
        transcript_path = Path(tmp_dir) / "input.txt"
        output_dir = Path(tmp_dir) / "output"
        output_dir.mkdir()

        raw_path = Path(tmp_dir) / "input_raw.webm"
        raw_path.write_bytes(audio_bytes)

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw_path),
                "-ar",
                "16000",
                "-ac",
                "1",
                str(audio_path),
            ],
            capture_output=True,
            check=True,
        )

        transcript_path.write_text(transcript.strip(), encoding="utf-8")

        result = subprocess.run(
            [
                "mfa",
                "align",
                str(tmp_dir),
                MFA_DICTIONARY,
                MFA_ACOUSTIC_MODEL,
                str(output_dir),
                "--clean",
                "--quiet",
            ],
            capture_output=True,
            timeout=120,
        )

        if result.returncode != 0:
            raise RuntimeError(result.stderr.decode("utf-8", errors="ignore")[:300])

        textgrid_files = list(output_dir.glob("**/*.TextGrid"))
        if not textgrid_files:
            raise RuntimeError("MFA returned no TextGrid output")

        return _parse_textgrid(textgrid_files[0])

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _parse_textgrid(textgrid_path: Path) -> list[dict]:
    content = textgrid_path.read_text(encoding="utf-8")
    lines = content.split("\n")

    words = []
    phones = []
    current_tier = None
    index = 0

    while index < len(lines):
        line = lines[index].strip()

        if '"words"' in line.lower():
            current_tier = "words"
        elif '"phones"' in line.lower():
            current_tier = "phones"

        if line.startswith("xmin") and index + 2 < len(lines):
            try:
                xmin = float(lines[index].split("=")[1].strip())
                xmax = float(lines[index + 1].split("=")[1].strip())
                text_line = lines[index + 2].strip()
                if "text" in text_line:
                    text = text_line.split("=")[1].strip().strip('"')
                    if text and text not in ("sp", "sil"):
                        entry = {
                            "text": text,
                            "start_ms": int(xmin * 1000),
                            "end_ms": int(xmax * 1000),
                        }
                        if current_tier == "words":
                            words.append(entry)
                        elif current_tier == "phones":
                            phones.append(entry)
            except (IndexError, ValueError):
                pass

        index += 1

    result = []
    for word in words:
        word_phones = [
            phone["text"]
            for phone in phones
            if phone["start_ms"] >= word["start_ms"] and phone["end_ms"] <= word["end_ms"] + 20
        ]
        result.append(
            {
                "word": word["text"],
                "start_ms": word["start_ms"],
                "end_ms": word["end_ms"],
                "phonemes": word_phones,
            }
        )

    return result


def _dummy_alignment(transcript: str) -> list[dict]:
    words = transcript.strip().split()
    avg_ms = 500
    result = []
    for index, word in enumerate(words):
        result.append(
            {
                "word": word,
                "start_ms": index * avg_ms,
                "end_ms": (index + 1) * avg_ms,
                "phonemes": [],
                "confidence": None,
            }
        )
    return result
