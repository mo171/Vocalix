import os
import httpx
import tempfile
import numpy as np
from src.lib.logger import get_logger

logger = get_logger(__name__)

_wav2vec_model = None
_wav2vec_processor = None


def _get_wav2vec():
    global _wav2vec_model, _wav2vec_processor
    if _wav2vec_model is None:
        from transformers import Wav2Vec2Processor, Wav2Vec2ForCTC
        import torch

        model_name = os.environ.get(
            "WAV2VEC_MODEL", "facebook/wav2vec2-base-960h"
        )
        logger.info("Loading Wav2Vec2 model", extra={"model": model_name})
        _wav2vec_processor = Wav2Vec2Processor.from_pretrained(model_name)
        _wav2vec_model = Wav2Vec2ForCTC.from_pretrained(model_name)
        _wav2vec_model.eval()
        logger.info("Wav2Vec2 model loaded")

    return _wav2vec_model, _wav2vec_processor


async def score_pronunciation(
    audio_url: str,
    transcript: str | None = None,
) -> float:
    """
    Score pronunciation using Wav2Vec2.
    Returns a score 0–100.

    Method:
    - Run Wav2Vec2 CTC on the audio
    - Compare predicted phoneme sequence to expected
    - Compute similarity ratio → normalize to 0–100
    """
    import torch
    import torchaudio

    async with httpx.AsyncClient() as client:
        response = await client.get(audio_url, timeout=30.0)
        response.raise_for_status()
        audio_bytes = response.content

    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        model, processor = _get_wav2vec()

        # Load and resample to 16kHz (Wav2Vec2 requirement)
        waveform, sample_rate = torchaudio.load(tmp_path)
        if sample_rate != 16000:
            resampler = torchaudio.transforms.Resample(sample_rate, 16000)
            waveform = resampler(waveform)

        # Mono
        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)

        input_values = processor(
            waveform.squeeze().numpy(),
            sampling_rate=16000,
            return_tensors="pt",
        ).input_values

        with torch.no_grad():
            logits = model(input_values).logits

        # Decode predicted transcription
        predicted_ids = torch.argmax(logits, dim=-1)
        predicted_text = processor.batch_decode(predicted_ids)[0].lower().strip()

        # Compare to reference transcript
        if transcript:
            score = _compute_similarity(predicted_text, transcript.lower().strip())
        else:
            # No reference — use confidence proxy (mean softmax of top token)
            probs = torch.softmax(logits, dim=-1)
            score = float(probs.max(dim=-1).values.mean().item()) * 100

        score = round(min(max(score, 0.0), 100.0), 2)
        logger.info("Pronunciation scored", extra={"score": score})
        return score

    finally:
        os.unlink(tmp_path)


def _compute_similarity(predicted: str, reference: str) -> float:
    """
    Word-level accuracy: matching words / total reference words × 100.
    Simple but effective for pronunciation scoring proxy.
    """
    pred_words = predicted.split()
    ref_words = reference.split()

    if not ref_words:
        return 50.0

    matches = sum(
        1 for p, r in zip(pred_words, ref_words) if p == r
    )
    return (matches / len(ref_words)) * 100