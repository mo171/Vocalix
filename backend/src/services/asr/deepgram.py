import os
from deepgram import DeepgramClient, PrerecordedOptions, LiveOptions
from src.lib.logger import get_logger

logger = get_logger(__name__)

_client: DeepgramClient | None = None


def get_deepgram_client() -> DeepgramClient:
    global _client
    if _client is None:
        _client = DeepgramClient(api_key=os.environ["DEEPGRAM_API_KEY"])
        logger.info("Deepgram client initialised")
    return _client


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

    transcript = (
        response["results"]["channels"][0]
        ["alternatives"][0]["transcript"]
    )

    logger.info(
        "Deepgram transcription complete",
        extra={"length": len(transcript)},
    )
    return {
        "transcript": transcript,
        "raw": response,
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
