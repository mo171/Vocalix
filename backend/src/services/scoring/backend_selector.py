import os

HEURISTIC_CLOUD_BACKEND = "heuristic_cloud"
LEGACY_ACOUSTIC_BACKEND = "legacy_acoustic"
WORKBENCH_SCOPE = "workbench"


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


def get_workbench_asr_provider() -> str:
    provider = (os.environ.get("WORKBENCH_ASR_PROVIDER") or "openai").strip().lower()
    return provider if provider in {"openai", "deepgram"} else "openai"


def is_workbench_strict_acoustic() -> bool:
    raw = (os.environ.get("WORKBENCH_STRICT_ACOUSTIC") or "true").strip().lower()
    return raw in {"1", "true", "yes", "on"}


def is_workbench_acoustic_fallback_enabled() -> bool:
    raw = (os.environ.get("WORKBENCH_ACOUSTIC_ALLOW_HEURISTIC_FALLBACK") or "false").strip().lower()
    return raw in {"1", "true", "yes", "on"}


def should_preload_workbench_acoustic_model() -> bool:
    raw = (os.environ.get("WORKBENCH_PRELOAD_ACOUSTIC_MODEL") or "true").strip().lower()
    return raw in {"1", "true", "yes", "on"}

