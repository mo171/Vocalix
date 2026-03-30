import shutil
import subprocess
import tempfile
from pathlib import Path

import httpx
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def download_audio_to_wav(
    audio_url: str,
    *,
    target_sample_rate: int = 16000,
) -> tuple[object, int, str]:
    """
    Download an uploaded browser audio file and normalize it to WAV.

    Returns:
        waveform, sample_rate, temp_dir

    Caller must remove temp_dir when finished.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(audio_url, timeout=30.0)
        response.raise_for_status()
        audio_bytes = response.content

    tmp_dir = tempfile.mkdtemp()
    raw_path = Path(tmp_dir) / "input.webm"
    wav_path = Path(tmp_dir) / "input.wav"
    raw_path.write_bytes(audio_bytes)

    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw_path),
                "-ar",
                str(target_sample_rate),
                "-ac",
                "1",
                str(wav_path),
            ],
            capture_output=True,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.decode(errors="ignore")[:300] if exc.stderr else ""
        logger.error(
            "Audio conversion failed",
            extra={"audio_url": audio_url, "stderr": stderr},
        )
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise RuntimeError(f"ffmpeg conversion failed: {stderr or exc}") from exc

    try:
        import torchaudio
    except Exception as exc:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise RuntimeError(
            "torchaudio is required for legacy acoustic mode. "
            "Install optional dependencies from requirements-acoustic.txt"
        ) from exc

    waveform, sample_rate = torchaudio.load(str(wav_path))
    return waveform, sample_rate, tmp_dir
