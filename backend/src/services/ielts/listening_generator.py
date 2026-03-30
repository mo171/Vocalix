from __future__ import annotations

import json
import os
from uuid import uuid4

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import ValidationError

from src.lib.logger import get_logger
from src.lib.openai import llm_invoke
from src.models.ielts import (
    IELTSListeningExercise,
    IELTSListeningPreferences,
    IELTSListeningQuestion,
    IELTSListeningQuestionType,
    IELTSListeningScriptTurn,
    IELTSListeningSpeaker,
)

logger = get_logger(__name__)


async def generate_listening_exercise(
    preferences: IELTSListeningPreferences,
) -> IELTSListeningExercise:
    if not os.environ.get("OPENAI_API_KEY"):
        logger.info("OPENAI_API_KEY missing, using fallback IELTS listening generator")
        return _fallback_exercise(preferences)

    try:
        raw = await llm_invoke(
            [
                SystemMessage(content=_build_generation_prompt()),
                HumanMessage(content=json.dumps(preferences.model_dump(mode="json"), ensure_ascii=True)),
            ],
            temperature=0.5,
            json_mode=True,
        )
        payload = json.loads(raw)
        exercise = _normalize_generated_payload(payload, preferences)
        logger.info(
            "IELTS listening practice exercise generated",
            extra={"exercise_id": exercise.id, "topic": exercise.topic, "generated_by": exercise.generated_by},
        )
        return exercise
    except Exception as exc:
        logger.warning(
            "Falling back to deterministic IELTS exercise generation",
            extra={"topic": preferences.topic, "error": str(exc)},
        )
        return _fallback_exercise(preferences)


def _build_generation_prompt() -> str:
    return (
        "You are generating an IELTS-inspired listening practice exercise for practice mode only.\n"
        "Return valid JSON only.\n"
        "Rules:\n"
        "- Create a natural conversation between exactly 2 speakers.\n"
        "- Match the provided topic, difficulty, accent, speed, and vocabulary level.\n"
        "- Keep the script around 10 to 14 turns total.\n"
        "- Include 5 to 8 key facts.\n"
        "- Generate 4 to 6 comprehension questions.\n"
        "- Allowed question types are multiple_choice and short_answer.\n"
        "- Every question must include: id, type, question, options, answer, explanation.\n"
        "- For short_answer questions, options must be an empty array.\n"
        "- For multiple_choice questions, provide exactly 4 options.\n"
        "- Keep answers unambiguous and grounded in the script.\n"
        "- Use this JSON shape: "
        "{title, setting, speakers:[{id,name,role}], script:[{speaker_id,text}], key_facts:[...], questions:[...]}"
    )


def _normalize_generated_payload(
    payload: dict,
    preferences: IELTSListeningPreferences,
) -> IELTSListeningExercise:
    try:
        speakers = payload.get("speakers") or []
        if len(speakers) != 2:
            raise ValueError("expected exactly 2 speakers")

        normalized_questions = []
        question_count = max(4, min(preferences.question_count, 6))
        for index, question in enumerate((payload.get("questions") or [])[:question_count], start=1):
            q_type_raw = question.get("type", IELTSListeningQuestionType.multiple_choice.value)
            q_type = (
                IELTSListeningQuestionType.short_answer
                if q_type_raw == IELTSListeningQuestionType.short_answer.value
                else IELTSListeningQuestionType.multiple_choice
            )
            options = question.get("options") or []
            if q_type == IELTSListeningQuestionType.multiple_choice:
                options = [str(option).strip() for option in options if str(option).strip()][:4]
                if len(options) < 4:
                    raise ValueError("multiple_choice question missing options")
            else:
                options = []

            normalized_questions.append(
                IELTSListeningQuestion(
                    id=str(question.get("id") or f"q{index}"),
                    type=q_type,
                    question=str(question.get("question") or f"Question {index}").strip(),
                    options=options,
                    answer=str(question.get("answer") or "").strip(),
                    explanation=str(question.get("explanation") or "Listen for the exact detail in the conversation.").strip(),
                )
            )

        if len(normalized_questions) < 4:
            raise ValueError("not enough questions")

        exercise = IELTSListeningExercise(
            id=f"listen_{uuid4().hex[:12]}",
            title=str(payload.get("title") or f"{preferences.topic.title()} Listening Practice").strip(),
            topic=preferences.topic,
            difficulty=preferences.difficulty,
            accent=preferences.accent,
            speed=preferences.speed,
            vocabulary_level=preferences.vocabulary_level,
            duration_target_sec=preferences.duration_target_sec,
            setting=str(payload.get("setting") or f"A practice conversation about {preferences.topic}.").strip(),
            speakers=[
                IELTSListeningSpeaker(
                    id=str(speaker.get("id") or f"s{idx}"),
                    name=str(speaker.get("name") or f"Speaker {idx}").strip(),
                    role=str(speaker.get("role") or "speaker").strip(),
                )
                for idx, speaker in enumerate(speakers, start=1)
            ],
            script=[
                IELTSListeningScriptTurn(
                    speaker_id=str(turn.get("speaker_id") or speakers[0].get("id") or "s1"),
                    text=str(turn.get("text") or "").strip(),
                )
                for turn in (payload.get("script") or [])
                if str(turn.get("text") or "").strip()
            ],
            key_facts=[str(item).strip() for item in (payload.get("key_facts") or []) if str(item).strip()][:8],
            questions=normalized_questions,
            generated_by="llm",
        )
        if len(exercise.script) < 6:
            raise ValueError("script too short")
        return exercise
    except (ValidationError, ValueError, TypeError) as exc:
        raise ValueError(f"invalid LLM payload: {exc}") from exc


def _fallback_exercise(preferences: IELTSListeningPreferences) -> IELTSListeningExercise:
    speaker_a = IELTSListeningSpeaker(id="a", name="Asha", role="student")
    speaker_b = IELTSListeningSpeaker(id="b", name="Noah", role="event coordinator")
    topic_title = preferences.topic.strip().title()

    script = [
        IELTSListeningScriptTurn(speaker_id="a", text=f"Hi, I'm calling about the {preferences.topic} workshop happening this Saturday."),
        IELTSListeningScriptTurn(speaker_id="b", text="Sure. The workshop starts at 10 a.m. and finishes at 12 noon."),
        IELTSListeningScriptTurn(speaker_id="a", text="Great. I saw two locations online. Is it at the City Library or the Community Hall?"),
        IELTSListeningScriptTurn(speaker_id="b", text="It's at the Community Hall on Lake Road, not the library."),
        IELTSListeningScriptTurn(speaker_id="a", text="Thanks. Do I need to bring anything with me?"),
        IELTSListeningScriptTurn(speaker_id="b", text="Please bring a notebook and a photo ID for registration."),
        IELTSListeningScriptTurn(speaker_id="a", text="Okay. Is there a fee, or is it free for new members?"),
        IELTSListeningScriptTurn(speaker_id="b", text="New members pay 300 rupees, and returning members pay 200."),
        IELTSListeningScriptTurn(speaker_id="a", text="That sounds fine. Can I register today and pay at the desk?"),
        IELTSListeningScriptTurn(speaker_id="b", text="Yes, but registration closes on Friday evening at 6 p.m."),
        IELTSListeningScriptTurn(speaker_id="a", text="Perfect. Please put me down for one seat under Asha Mehta."),
        IELTSListeningScriptTurn(speaker_id="b", text="Done. You'll receive a confirmation message within the next hour."),
    ]

    return IELTSListeningExercise(
        id=f"listen_{uuid4().hex[:12]}",
        title=f"{topic_title} Practice Conversation",
        topic=preferences.topic,
        difficulty=preferences.difficulty,
        accent=preferences.accent,
        speed=preferences.speed,
        vocabulary_level=preferences.vocabulary_level,
        duration_target_sec=preferences.duration_target_sec,
        setting=f"A learner is calling an event coordinator about a {preferences.topic} workshop.",
        speakers=[speaker_a, speaker_b],
        script=script,
        key_facts=[
            "The workshop is on Saturday.",
            "It starts at 10 a.m.",
            "The venue is the Community Hall on Lake Road.",
            "The learner should bring a notebook and photo ID.",
            "New members pay 300 rupees.",
            "Registration closes on Friday at 6 p.m.",
        ],
        questions=[
            IELTSListeningQuestion(
                id="q1",
                type=IELTSListeningQuestionType.multiple_choice,
                question="Where will the workshop take place?",
                options=["City Library", "Community Hall", "Town School", "Sports Center"],
                answer="Community Hall",
                explanation="The coordinator says the workshop is at the Community Hall on Lake Road.",
            ),
            IELTSListeningQuestion(
                id="q2",
                type=IELTSListeningQuestionType.short_answer,
                question="What time does the workshop start?",
                options=[],
                answer="10 a.m.",
                explanation="The coordinator clearly says it starts at 10 a.m.",
            ),
            IELTSListeningQuestion(
                id="q3",
                type=IELTSListeningQuestionType.multiple_choice,
                question="What should the learner bring for registration?",
                options=["Passport and pen", "Notebook and photo ID", "Laptop and ticket", "Water bottle and form"],
                answer="Notebook and photo ID",
                explanation="The caller is told to bring a notebook and a photo ID.",
            ),
            IELTSListeningQuestion(
                id="q4",
                type=IELTSListeningQuestionType.short_answer,
                question="How much do new members pay?",
                options=[],
                answer="300 rupees",
                explanation="The coordinator says new members pay 300 rupees.",
            ),
            IELTSListeningQuestion(
                id="q5",
                type=IELTSListeningQuestionType.multiple_choice,
                question="When does registration close?",
                options=["Thursday morning", "Friday evening at 6 p.m.", "Saturday at 10 a.m.", "Saturday noon"],
                answer="Friday evening at 6 p.m.",
                explanation="The speaker says registration closes on Friday evening at 6 p.m.",
            ),
        ][: preferences.question_count],
        generated_by="fallback",
    )
