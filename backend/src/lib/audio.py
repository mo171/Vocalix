import shutil
import tempfile
import time
from pathlib import Path

import httpx
import numpy as np
from scipy.io import wavfile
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
    waveform_np, sample_rate, tmp_dir = await download_audio_to_wav_numpy(
        audio_url=audio_url,
        target_sample_rate=target_sample_rate,
    )
    try:
        import torch
    except Exception as exc:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise RuntimeError(
            "PyTorch is required for acoustic scoring. "
            "Install optional dependencies from requirements-acoustic.txt"
        ) from exc

    waveform = torch.from_numpy(np.ascontiguousarray(waveform_np)).unsqueeze(0)
    return waveform, sample_rate, tmp_dir


async def download_audio_to_wav_numpy(
    audio_url: str,
    *,
    target_sample_rate: int = 16000,
) -> tuple[np.ndarray, int, str]:
    """
    Download browser audio and return mono float32 waveform in [-1, 1].

    Returns:
        waveform_np, sample_rate, temp_dir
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
        _convert_audio_to_wav(raw_path=raw_path, wav_path=wav_path, target_sample_rate=target_sample_rate)
        sample_rate, waveform = wavfile.read(str(wav_path))
        waveform_np = _to_mono_float32(waveform)

        if sample_rate != target_sample_rate:
            waveform_np = _resample_float32(waveform_np, sample_rate, target_sample_rate)
            sample_rate = target_sample_rate

        if waveform_np.size == 0:
            raise RuntimeError("Decoded audio is empty")

        return waveform_np, int(sample_rate), tmp_dir
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise


def _convert_audio_with_pyav(raw_path: Path, wav_path: Path, target_sample_rate: int) -> None:
    """
    Decode and resample browser audio with PyAV only (no system ffmpeg command).
    """
    started = time.perf_counter()
    try:
        import av
    except Exception as exc:
        raise RuntimeError(
            "Audio conversion requires PyAV (`pip install av`)."
        ) from exc

    try:
        with av.open(str(raw_path)) as container:
            audio_stream = next((s for s in container.streams if s.type == "audio"), None)
            if audio_stream is None:
                raise RuntimeError("No audio stream found in uploaded file")

            chunks: list[np.ndarray] = []
            frame_count = 0
            max_frames = 20000
            for frame in container.decode(audio_stream):
                frame_count += 1
                if frame_count > max_frames:
                    raise RuntimeError("PyAV decode exceeded safe frame limit")

                arr = frame.to_ndarray()
                if arr is None or getattr(arr, "size", 0) == 0:
                    continue

                arr = np.asarray(arr)
                if arr.ndim == 2:
                    # (channels, samples) -> mono
                    mono = np.mean(arr.astype(np.float32), axis=0)
                else:
                    mono = arr.astype(np.float32).squeeze()

                # Normalize frame dtype.
                if np.issubdtype(arr.dtype, np.integer):
                    max_int = np.iinfo(arr.dtype).max
                    mono = mono / max(max_int, 1)

                if mono.size:
                    chunks.append(mono.astype(np.float32))

            if not chunks:
                raise RuntimeError("PyAV conversion produced empty audio")

            waveform = np.concatenate(chunks, axis=0).astype(np.float32)
            if waveform.size == 0:
                raise RuntimeError("PyAV conversion produced silent/empty waveform")

            # Resample in numpy path to keep conversion fully pip-only.
            waveform = _resample_float32(waveform, int(audio_stream.rate or target_sample_rate), target_sample_rate)
            pcm = np.clip(waveform, -1.0, 1.0)
            pcm = (pcm * 32767.0).astype(np.int16)
            wavfile.write(str(wav_path), target_sample_rate, pcm)

            logger.info(
                "PyAV audio conversion complete",
                extra={
                    "frame_count": frame_count,
                    "sample_rate": target_sample_rate,
                    "duration_ms": int((time.perf_counter() - started) * 1000),
                },
            )
    except Exception as exc:
        raise RuntimeError(f"PyAV conversion failed: {exc}") from exc


def _convert_audio_to_wav(raw_path: Path, wav_path: Path, target_sample_rate: int) -> None:
    _convert_audio_with_pyav(raw_path, wav_path, target_sample_rate)


def _to_mono_float32(waveform: np.ndarray) -> np.ndarray:
    data = np.asarray(waveform)
    if data.ndim == 2:
        data = np.mean(data, axis=1)
    data = data.squeeze()

    if np.issubdtype(data.dtype, np.integer):
        max_int = np.iinfo(data.dtype).max
        data = data.astype(np.float32) / max(max_int, 1)
    else:
        data = data.astype(np.float32)

    return np.clip(data, -1.0, 1.0)


def _resample_float32(waveform: np.ndarray, source_rate: int, target_rate: int) -> np.ndarray:
    if source_rate == target_rate:
        return waveform.astype(np.float32, copy=False)

    try:
        import librosa

        return librosa.resample(waveform, orig_sr=source_rate, target_sr=target_rate).astype(np.float32)
    except Exception:
        # Linear interpolation fallback keeps runtime pip-only when librosa backend fails.
        duration = len(waveform) / max(source_rate, 1)
        target_len = max(1, int(round(duration * target_rate)))
        if len(waveform) == 1:
            return np.repeat(waveform, target_len).astype(np.float32)

        src_idx = np.linspace(0.0, len(waveform) - 1, num=len(waveform), dtype=np.float32)
        dst_idx = np.linspace(0.0, len(waveform) - 1, num=target_len, dtype=np.float32)
        return np.interp(dst_idx, src_idx, waveform).astype(np.float32)
