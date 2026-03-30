from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from time import time

from src.lib.logger import get_logger
from src.models.ielts import (
    IELTSListeningAnswer,
    IELTSListeningExercise,
    IELTSListeningQuestionResult,
    IELTSListeningSubmitResponse,
)

logger = get_logger(__name__)


def create_answer_token(exercise: IELTSListeningExercise) -> str:
    payload = {
        "exercise_id": exercise.id,
        "issued_at": int(time()),
        "questions": [
            {
                "id": question.id,
                "question": question.question,
                "answer": question.answer,
                "explanation": question.explanation,
            }
            for question in exercise.questions
        ],
    }
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    signature = hmac.new(_token_secret(), body, hashlib.sha256).hexdigest().encode("ascii")
    return f"{_b64(body)}.{_b64(signature)}"


def score_listening_submission(
    exercise_id: str,
    answer_token: str,
    answers: list[IELTSListeningAnswer],
) -> IELTSListeningSubmitResponse:
    payload = _decode_answer_token(answer_token, exercise_id)
    answer_map = {
        item.question_id: item.answer.strip()
        for item in answers
        if item.answer is not None
    }

    results: list[IELTSListeningQuestionResult] = []
    correct_answers = 0
    for question in payload["questions"]:
        user_answer = answer_map.get(question["id"], "")
        is_correct = _normalize(user_answer) == _normalize(question["answer"])
        if is_correct:
            correct_answers += 1

        results.append(
            IELTSListeningQuestionResult(
                question_id=question["id"],
                question=question["question"],
                user_answer=user_answer,
                correct_answer=question["answer"],
                correct=is_correct,
                explanation=question["explanation"],
            )
        )

    total_questions = len(results)
    score_percent = round((correct_answers / max(total_questions, 1)) * 100, 2)

    if score_percent >= 80:
        feedback_summary = "Strong listening accuracy. You are catching the main details well."
    elif score_percent >= 50:
        feedback_summary = "Good start. Review the missed details and replay the conversation slowly."
    else:
        feedback_summary = "Focus on key facts like time, place, price, and instructions. Short repeat practice will help."

    logger.info(
        "IELTS listening practice scored",
        extra={"exercise_id": exercise_id, "correct_answers": correct_answers, "total_questions": total_questions},
    )

    return IELTSListeningSubmitResponse(
        exercise_id=exercise_id,
        total_questions=total_questions,
        correct_answers=correct_answers,
        score_percent=score_percent,
        feedback_summary=feedback_summary,
        results=results,
    )


def _decode_answer_token(token: str, expected_exercise_id: str) -> dict:
    try:
        body_encoded, sig_encoded = token.split(".", 1)
        body = _unb64(body_encoded)
        signature = _unb64(sig_encoded).decode("ascii")
    except Exception as exc:
        raise ValueError("Invalid answer token format") from exc

    expected_signature = hmac.new(_token_secret(), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected_signature):
        raise ValueError("Invalid answer token signature")

    payload = json.loads(body.decode("utf-8"))
    if payload.get("exercise_id") != expected_exercise_id:
        raise ValueError("Answer token does not match exercise")
    return payload


def _token_secret() -> bytes:
    secret = (
        os.environ.get("IELTS_PRACTICE_SECRET")
        or os.environ.get("SUPABASE_ANON_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or "dev-ielts-practice-secret"
    )
    return secret.encode("utf-8")


def _normalize(value: str) -> str:
    text = " ".join((value or "").strip().lower().split())
    return text.replace(".", "")


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _unb64(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)
