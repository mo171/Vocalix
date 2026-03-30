import os

HEURISTIC_CLOUD_BACKEND = "heuristic_cloud"
LEGACY_ACOUSTIC_BACKEND = "legacy_acoustic"


def get_pronunciation_backend() -> str:
    backend = (os.environ.get("PRONUNCIATION_BACKEND") or HEURISTIC_CLOUD_BACKEND).strip().lower()
    if backend not in {HEURISTIC_CLOUD_BACKEND, LEGACY_ACOUSTIC_BACKEND}:
        return HEURISTIC_CLOUD_BACKEND
    return backend


def is_legacy_acoustic_enabled() -> bool:
    raw = (os.environ.get("ENABLE_LEGACY_ACOUSTIC") or "false").strip().lower()
    return raw in {"1", "true", "yes", "on"}


def should_use_legacy_acoustic() -> bool:
    return get_pronunciation_backend() == LEGACY_ACOUSTIC_BACKEND and is_legacy_acoustic_enabled()

