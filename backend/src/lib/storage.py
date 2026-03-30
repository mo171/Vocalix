import uuid
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)

AUDIO_BUCKET = "audio-recordings"
IELTS_AUDIO_BUCKET = AUDIO_BUCKET


async def upload_audio(
    file_bytes: bytes,
    user_id: str,
    session_id: str,
    turn_id: str | None = None,
    content_type: str = "audio/webm",
) -> str:
    """
    Upload audio bytes to Supabase Storage.
    Returns a signed URL valid for 7 days.

    Storage path:
        {user_id}/{session_id}/{turn_id or uuid}.webm
    """
    client = get_service_client()
    filename = f"{turn_id or uuid.uuid4()}.webm"
    path = f"{user_id}/{session_id}/{filename}"

    client.storage.from_(AUDIO_BUCKET).upload(
        path=path,
        file=file_bytes,
        file_options={"content-type": content_type},
    )

    signed = client.storage.from_(AUDIO_BUCKET).create_signed_url(
        path=path,
        expires_in=604800,  # 7 days
    )
    url = signed["signedURL"]

    logger.info(
        "Audio uploaded",
        extra={"path": path, "user_id": user_id, "session_id": session_id},
    )
    return url


async def delete_audio(path: str) -> None:
    """Remove an audio file from storage."""
    client = get_service_client()
    client.storage.from_(AUDIO_BUCKET).remove([path])
    logger.info("Audio deleted", extra={"path": path})


def get_audio_path(user_id: str, session_id: str, turn_id: str) -> str:
    """Reconstruct storage path from identifiers."""
    return f"{user_id}/{session_id}/{turn_id}.webm"


def _ielts_audio_path(user_id: str, exercise_id: str, extension: str = "mp3") -> str:
    return f"{user_id}/ielts/{exercise_id}.{extension}"


def upload_ielts_audio(
    file_bytes: bytes,
    user_id: str,
    exercise_id: str,
    content_type: str = "audio/mpeg",
) -> str:
    """
    Upload generated IELTS conversation audio and return its storage path.
    """
    client = get_service_client()
    path = _ielts_audio_path(user_id, exercise_id)

    try:
        client.storage.from_(IELTS_AUDIO_BUCKET).upload(
            path=path,
            file=file_bytes,
            file_options={"content-type": content_type},
        )
    except Exception as exc:
        raise RuntimeError(
            f"Failed to upload IELTS audio to bucket '{IELTS_AUDIO_BUCKET}'. "
            "Create this bucket in Supabase Storage."
        ) from exc

    logger.info(
        "IELTS listening audio uploaded",
        extra={"path": path, "user_id": user_id, "exercise_id": exercise_id},
    )
    return path


def get_ielts_audio_url(path: str, expires_in: int = 300) -> str:
    client = get_service_client()
    signed = client.storage.from_(IELTS_AUDIO_BUCKET).create_signed_url(
        path=path,
        expires_in=expires_in,
    )
    return signed.get("signedURL") or signed.get("signedUrl")


def create_audio_signed_url(path: str, expires_in: int = 3600) -> str | None:
    """
    Create a signed URL for a previously uploaded audio file.

    Returns None when the path is blank or signing fails.
    """
    if not path:
        return None

    client = get_service_client()
    try:
        signed = client.storage.from_(AUDIO_BUCKET).create_signed_url(
            path=path,
            expires_in=expires_in,
        )
        return signed.get("signedURL") or signed.get("signedUrl")
    except Exception as exc:
        logger.warning(
            "Audio signing failed",
            extra={"path": path, "error": str(exc)},
        )
        return None
