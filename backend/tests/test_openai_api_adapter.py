from src.services.asr.openai_api import _extract_words


def test_extract_words_skips_invalid_entries():
    payload = {
        "words": [
            {"word": " hello ", "start": 0.1, "end": 0.4, "confidence": 0.9},
            {"word": "", "start": 0.5, "end": 0.7},
            {"word": "world", "start": "bad", "end": 1.0},
        ]
    }

    result = _extract_words(payload)
    assert result == [
        {"word": "hello", "start": 0.1, "end": 0.4, "confidence": 0.9},
    ]
