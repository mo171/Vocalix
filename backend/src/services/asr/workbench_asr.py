from src.lib.logger import get_logger
from src.services.scoring.backend_selector import get_workbench_asr_provider

logger = get_logger(__name__)


async def transcribe_with_timestamps_workbench(audio_url: str) -> dict:
    provider = get_workbench_asr_provider()
    if provider == "deepgram":
        from src.services.asr.deepgram import transcribe_with_timestamps as deepgram_transcribe_with_timestamps

        result = await deepgram_transcribe_with_timestamps(audio_url)
        return {**result, "provider": "deepgram", "model": "nova-2"}

    from src.services.asr.openai_api import transcribe_with_timestamps as openai_transcribe_with_timestamps

    result = await openai_transcribe_with_timestamps(audio_url)
    logger.info(
        "Workbench ASR provider used",
        extra={"provider": result.get("provider"), "model": result.get("model")},
    )
    return result
