from src.services.scoring.word_scorer import (
    apply_pronunciation_dictionary_flags,
    extract_weak_phonemes,
)


def test_dictionary_flags_incorrect_for_clear_substitution(monkeypatch):
    phones = {
        "cat": ["K", "AE", "T"],
        "bat": ["B", "AE", "T"],
    }
    monkeypatch.setattr(
        "src.services.scoring.word_scorer._lookup_word_phones",
        lambda word: phones.get(word.lower(), []),
    )

    scored = [{"word": "cat", "score": 96.0, "status": "correct", "start_ms": 0, "end_ms": 300, "phonemes": None}]
    alignments = [{"word": "bat", "start_ms": 0, "end_ms": 300}]

    updated = apply_pronunciation_dictionary_flags(scored, alignments)
    assert updated[0]["status"] == "incorrect"
    assert updated[0]["score"] <= 49.0
    assert updated[0]["phonemes"] == "/K/ /AE/ /T/"


def test_dictionary_flags_partial_for_close_pronunciation(monkeypatch):
    phones = {
        "ship": ["SH", "IH", "P"],
        "sheep": ["SH", "IY", "P"],
    }
    monkeypatch.setattr(
        "src.services.scoring.word_scorer._lookup_word_phones",
        lambda word: phones.get(word.lower(), []),
    )

    scored = [{"word": "ship", "score": 92.0, "status": "correct", "start_ms": 0, "end_ms": 300, "phonemes": None}]
    alignments = [{"word": "sheep", "start_ms": 0, "end_ms": 300}]

    updated = apply_pronunciation_dictionary_flags(scored, alignments)
    assert updated[0]["status"] == "partial"
    assert updated[0]["score"] <= 74.0


def test_dictionary_flags_leave_correct_words_unchanged(monkeypatch):
    monkeypatch.setattr("src.services.scoring.word_scorer._lookup_word_phones", lambda _word: [])

    scored = [{"word": "hello", "score": 88.0, "status": "correct", "start_ms": 0, "end_ms": 300, "phonemes": None}]
    alignments = [{"word": "hello", "start_ms": 0, "end_ms": 300}]

    updated = apply_pronunciation_dictionary_flags(scored, alignments)
    assert updated[0]["status"] == "correct"
    assert updated[0]["score"] == 88.0


def test_extract_weak_phonemes_includes_partial_status_even_if_score_high(monkeypatch):
    monkeypatch.setattr("src.services.scoring.word_scorer._lookup_word_phones", lambda _word: ["K", "AE", "T"])

    weak = extract_weak_phonemes([{"word": "cat", "score": 72.0, "status": "partial"}], max_items=5)
    assert weak == ["/K/ /AE/ /T/"]
