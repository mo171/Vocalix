import os

from src.services.scoring.acoustic_word_scorer import (
    _align_target_to_heard_indices,
    get_acoustic_model_name,
    _score_from_phoneme_similarity,
    _strip_stress,
    _token_similarity_ratio,
)


def test_strip_stress_removes_numeric_suffix():
    assert _strip_stress("AH0") == "AH"
    assert _strip_stress("OW1") == "OW"


def test_phoneme_similarity_score_prefers_matching_sequences():
    good = _score_from_phoneme_similarity(["HH", "AH", "L", "OW"], ["HH", "AH", "L", "OW"], 0.8)
    bad = _score_from_phoneme_similarity(["HH", "AH", "L", "OW"], ["T", "EH", "S", "T"], 0.8)
    assert good > bad


def test_acoustic_model_name_prefers_workbench_override():
    os.environ["WORKBENCH_ACOUSTIC_MODEL"] = "model-a"
    os.environ["WAV2VEC_MODEL"] = "model-b"
    assert get_acoustic_model_name() == "model-a"


def test_token_similarity_handles_variants():
    assert _token_similarity_ratio("color", "colour") > 0.7
    assert _token_similarity_ratio("cat", "dog") < 0.5


def test_alignment_maps_missing_middle_word():
    mapping = _align_target_to_heard_indices(
        target_words=["i", "like", "green", "apple"],
        heard_words=["i", "green", "apple"],
    )
    assert mapping[0] == 0
    assert mapping[1] is None
    assert mapping[2] == 1
    assert mapping[3] == 2
