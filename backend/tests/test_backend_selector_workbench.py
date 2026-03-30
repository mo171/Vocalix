import os

from src.services.scoring.backend_selector import (
    get_workbench_asr_provider,
    is_workbench_acoustic_fallback_enabled,
    is_workbench_strict_acoustic,
    should_preload_workbench_acoustic_model,
)


def test_workbench_asr_provider_defaults_to_openai():
    os.environ.pop("WORKBENCH_ASR_PROVIDER", None)
    assert get_workbench_asr_provider() == "openai"


def test_workbench_asr_provider_validates_input():
    os.environ["WORKBENCH_ASR_PROVIDER"] = "deepgram"
    assert get_workbench_asr_provider() == "deepgram"

    os.environ["WORKBENCH_ASR_PROVIDER"] = "invalid-provider"
    assert get_workbench_asr_provider() == "openai"


def test_workbench_strict_acoustic_default_true():
    os.environ.pop("WORKBENCH_STRICT_ACOUSTIC", None)
    assert is_workbench_strict_acoustic() is True

    os.environ["WORKBENCH_STRICT_ACOUSTIC"] = "false"
    assert is_workbench_strict_acoustic() is False


def test_workbench_acoustic_fallback_default_false():
    os.environ.pop("WORKBENCH_ACOUSTIC_ALLOW_HEURISTIC_FALLBACK", None)
    assert is_workbench_acoustic_fallback_enabled() is False

    os.environ["WORKBENCH_ACOUSTIC_ALLOW_HEURISTIC_FALLBACK"] = "true"
    assert is_workbench_acoustic_fallback_enabled() is True


def test_workbench_preload_default_true():
    os.environ.pop("WORKBENCH_PRELOAD_ACOUSTIC_MODEL", None)
    assert should_preload_workbench_acoustic_model() is True

    os.environ["WORKBENCH_PRELOAD_ACOUSTIC_MODEL"] = "false"
    assert should_preload_workbench_acoustic_model() is False
