import os
from supabase import create_client, Client
from src.lib.logger import get_logger

logger = get_logger(__name__)

_service_client: Client | None = None
_anon_client: Client | None = None


def init_supabase() -> None:
    global _service_client, _anon_client

    url = os.environ["SUPABASE_URL"]
    service_key = os.environ["SUPABASE_SERVICE_ROLE_KEY"] 
    anon_key = os.environ["SUPABASE_ANON_KEY"]
    if not url or not service_key or not anon_key:
        raise ValueError("Supabase credentials are not set in environment variables.")

    _service_client = create_client(url, service_key)
    _anon_client = create_client(url, anon_key)

    logger.info("Supabase clients initialised")


def get_service_client() -> Client:
    """
    Service role client — bypasses RLS.
    Use ONLY in backend pipeline operations:
    scoring, report generation, agent logs, inngest jobs.
    Never expose directly to user-facing routes.
    """
    if _service_client is None:
        raise RuntimeError("Supabase not initialised. Call init_supabase() first.")
    return _service_client


def get_anon_client() -> Client:
    """
    Anon client — respects RLS.
    Use for user-scoped reads where Supabase JWT is present.
    """
    if _anon_client is None:
        raise RuntimeError("Supabase not initialised. Call init_supabase() first.")
    return _anon_client