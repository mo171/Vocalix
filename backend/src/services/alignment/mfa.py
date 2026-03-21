"""
Montreal Forced Aligner (MFA) — word-to-phoneme alignment.

MFA is installed via conda:
    conda install -c conda-forge montreal-forced-aligner
    mfa model download acoustic english_us_arpa
    mfa model download dictionary english_us_arpa

MFA runs as a subprocess — it takes an audio file + transcript
and returns a TextGrid with word and phoneme timing.

For real-time turns: MFA runs post-session via Inngest.
For workbench: MFA runs synchronously (user is waiting for result).
"""

import os
import json
import subprocess
import tempfile
import shutil
import httpx
from pathlib import Path
from src.lib.logger import get_logger

logger = get_logger(__name__)

MFA_ACOUSTIC_MODEL  = "english_us_arpa"
MFA_DICTIONARY      = "english_us_arpa"


async def align_audio(
    audio_url: str,
    transcript: str,
) -> list[dict]:
    """
    Run MFA alignment on audio + transcript.

    Returns word-level alignments:
    [
        {
            "word":      str,
            "start_ms":  int,
            "end_ms":    int,
            "phonemes":  list[str]
        }
    ]

    Falls back to Whisper word timestamps if MFA fails.
    """
    tmp_dir = tempfile.mkdtemp()

    try:
        # Download audio
        async with httpx.AsyncClient() as client:
            response = await client.get(audio_url, timeout=30.0)
            response.raise_for_status()
            audio_bytes = response.content

        audio_path      = Path(tmp_dir) / "input.wav"
        transcript_path = Path(tmp_dir) / "input.txt"
        output_dir      = Path(tmp_dir) / "output"
        output_dir.mkdir()

        # Write audio (convert to WAV if needed)
        raw_path = Path(tmp_dir) / "input_raw.webm"
        raw_path.write_bytes(audio_bytes)

        # Convert to 16kHz mono WAV using ffmpeg
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(raw_path),
                "-ar", "16000",
                "-ac", "1",
                str(audio_path),
            ],
            capture_output=True,
            check=True,
        )

        # Write transcript
        transcript_path.write_text(transcript.strip())

        # Run MFA
        result = subprocess.run(
            [
                "mfa", "align",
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
            logger.warning(
                "MFA alignment failed, falling back to Whisper timestamps",
                extra={"stderr": result.stderr.decode()[:200]},
            )
            return await _whisper_fallback_alignment(audio_url, transcript)

        # Parse TextGrid output
        textgrid_files = list(output_dir.glob("**/*.TextGrid"))
        if not textgrid_files:
            return await _whisper_fallback_alignment(audio_url, transcript)

        alignments = _parse_textgrid(textgrid_files[0])
        logger.info(
            "MFA alignment complete",
            extra={"word_count": len(alignments)},
        )
        return alignments

    except Exception as e:
        logger.error(
            "MFA alignment error",
            extra={"error": str(e)},
        )
        return await _whisper_fallback_alignment(audio_url, transcript)

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _parse_textgrid(textgrid_path: Path) -> list[dict]:
    """
    Parse Praat TextGrid file output from MFA.
    Extracts word and phoneme tiers.

    TextGrid format:
        - Tier 1: words (start, end, text)
        - Tier 2: phones (start, end, text)
    """
    content = textgrid_path.read_text(encoding="utf-8")
    lines   = content.split("\n")

    words       = []
    phones      = []
    current_tier = None
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if '"words"' in line.lower():
            current_tier = "words"
        elif '"phones"' in line.lower():
            current_tier = "phones"

        if line.startswith("xmin") and i + 2 < len(lines):
            try:
                xmin = float(lines[i].split("=")[1].strip())
                xmax = float(lines[i + 1].split("=")[1].strip())
                text_line = lines[i + 2].strip()
                if "text" in text_line:
                    text = text_line.split("=")[1].strip().strip('"')
                    if text and text not in ("", "sp", "sil"):
                        entry = {
                            "text":     text,
                            "start_ms": int(xmin * 1000),
                            "end_ms":   int(xmax * 1000),
                        }
                        if current_tier == "words":
                            words.append(entry)
                        elif current_tier == "phones":
                            phones.append(entry)
            except (IndexError, ValueError):
                pass
        i += 1

    # Map phonemes to words by time overlap
    result = []
    for word in words:
        word_phones = [
            p["text"] for p in phones
            if p["start_ms"] >= word["start_ms"]
            and p["end_ms"] <= word["end_ms"] + 20  # 20ms tolerance
        ]
        result.append({
            "word":     word["text"],
            "start_ms": word["start_ms"],
            "end_ms":   word["end_ms"],
            "phonemes": word_phones,
        })

    return result


async def _whisper_fallback_alignment(
    audio_url: str,
    transcript: str,
) -> list[dict]:
    """
    Fallback when MFA fails.
    Uses Whisper word timestamps (less accurate phoneme info).
    """
    from src.services.asr.whisper import transcribe_with_timestamps
    try:
        result = await transcribe_with_timestamps(audio_url)
        alignments = []
        for w in result.get("words", []):
            alignments.append({
                "word":     w["word"],
                "start_ms": int(w["start"] * 1000),
                "end_ms":   int(w["end"] * 1000),
                "phonemes": [],  # Whisper does not provide phonemes
            })
        return alignments
    except Exception as e:
        logger.error("Whisper fallback alignment failed", extra={"error": str(e)})
        return _dummy_alignment(transcript)


def _dummy_alignment(transcript: str) -> list[dict]:
    """
    Last-resort fallback — evenly distribute words across duration.
    Used when both MFA and Whisper fail.
    """
    words   = transcript.strip().split()
    avg_ms  = 500
    result  = []
    for i, word in enumerate(words):
        result.append({
            "word":     word,
            "start_ms": i * avg_ms,
            "end_ms":   (i + 1) * avg_ms,
            "phonemes": [],
        })
    return result