from fastapi import APIRouter, HTTPException
from src.models.onboarding import (
    OnboardingStartRequest,
    OnboardingStartResponse,
    SpeakingStepRequest,
    GrammarStepRequest,
    ListeningStepRequest,
    StepSubmitResponse,
    OnboardingCompleteRequest,
    OnboardingCompleteResponse,
    OnboardingStepEnum,
)
from src.agents.onboarding_agent import run_onboarding_scoring
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

# ── Correct answers (source of truth) ──
GRAMMAR_CORRECT = {"q1": "went", "q2": "had", "q3": "has"}
LISTENING_CORRECT = "The meeting"

STEP_ORDER = {
    OnboardingStepEnum.speaking: OnboardingStepEnum.grammar,
    OnboardingStepEnum.grammar: OnboardingStepEnum.listening,
    OnboardingStepEnum.listening: OnboardingStepEnum.complete,
    OnboardingStepEnum.complete: OnboardingStepEnum.complete,
}


@router.post("/start", response_model=OnboardingStartResponse)
async def start_onboarding(payload: OnboardingStartRequest):
    """
    Called when user lands on /onboarding.
    Returns current step so frontend can resume if dropped off.
    Creates onboarding_responses row if first time.
    """
    db = get_service_client()
    try:
        # Check if already completed
        user = (
            db.table("users")
            .select("onboarding_completed, onboarding_step")
            .eq("id", payload.user_id)
            .single()
            .execute()
        )
        data = user.data

        if data["onboarding_completed"]:
            return OnboardingStartResponse(
                user_id=payload.user_id,
                current_step=OnboardingStepEnum.complete,
                already_completed=True,
            )

        # Ensure onboarding_responses row exists
        existing = (
            db.table("onboarding_responses")
            .select("id")
            .eq("user_id", payload.user_id)
            .maybe_single()
            .execute()
        )
        if not existing.data:
            db.table("onboarding_responses").insert(
                {"user_id": payload.user_id}
            ).execute()

        return OnboardingStartResponse(
            user_id=payload.user_id,
            current_step=OnboardingStepEnum(data["onboarding_step"]),
            already_completed=False,
        )

    except Exception as e:
        logger.error("Onboarding start failed", extra={"error": str(e), "user_id": payload.user_id})
        raise HTTPException(status_code=500, detail="Failed to start onboarding")


@router.post("/submit/speaking", response_model=StepSubmitResponse)
async def submit_speaking(payload: SpeakingStepRequest):
    """
    Receives audio URL uploaded by frontend to Supabase Storage.
    Stores speaking audio details — scoring happens at /complete.
    """
    db = get_service_client()
    try:
        db.table("onboarding_responses").update(
            {
                "speaking_audio_url": payload.audio_url,
                "speaking_duration_ms": payload.duration_ms,
            }
        ).eq("user_id", payload.user_id).execute()

        # Advance step
        db.table("users").update(
            {"onboarding_step": "grammar"}
        ).eq("id", payload.user_id).execute()

        logger.info("Speaking step saved", extra={"user_id": payload.user_id})

        return StepSubmitResponse(
            user_id=payload.user_id,
            step=OnboardingStepEnum.speaking,
            next_step=OnboardingStepEnum.grammar,
        )

    except Exception as e:
        logger.error("Speaking submit failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to save speaking step")


@router.post("/submit/grammar", response_model=StepSubmitResponse)
async def submit_grammar(payload: GrammarStepRequest):
    """
    Receives grammar quiz answers.
    Scores immediately (pure Python, no LLM needed).
    """
    db = get_service_client()
    try:
        # Score grammar answers
        correct_count = sum(
            1 for q, ans in payload.answers.items()
            if GRAMMAR_CORRECT.get(q, "").lower() == ans.lower()
        )
        grammar_score = round((correct_count / len(GRAMMAR_CORRECT)) * 100, 2)

        db.table("onboarding_responses").update(
            {
                "grammar_answers": payload.answers,
                "grammar_score": grammar_score,
            }
        ).eq("user_id", payload.user_id).execute()

        # Advance step
        db.table("users").update(
            {"onboarding_step": "listening"}
        ).eq("id", payload.user_id).execute()

        logger.info(
            "Grammar step saved",
            extra={"user_id": payload.user_id, "score": grammar_score},
        )

        return StepSubmitResponse(
            user_id=payload.user_id,
            step=OnboardingStepEnum.grammar,
            next_step=OnboardingStepEnum.listening,
            step_score=grammar_score,
        )

    except Exception as e:
        logger.error("Grammar submit failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to save grammar step")


@router.post("/submit/listening", response_model=StepSubmitResponse)
async def submit_listening(payload: ListeningStepRequest):
    """
    Receives listening test answer.
    Scores immediately.
    """
    db = get_service_client()
    try:
        is_correct = payload.answer.strip().lower() == LISTENING_CORRECT.lower()

        db.table("onboarding_responses").update(
            {
                "listening_answer": payload.answer,
                "listening_correct": is_correct,
            }
        ).eq("user_id", payload.user_id).execute()

        # Advance step
        db.table("users").update(
            {"onboarding_step": "complete"}
        ).eq("id", payload.user_id).execute()

        logger.info(
            "Listening step saved",
            extra={"user_id": payload.user_id, "correct": is_correct},
        )

        return StepSubmitResponse(
            user_id=payload.user_id,
            step=OnboardingStepEnum.listening,
            next_step=OnboardingStepEnum.complete,
            step_score=100.0 if is_correct else 0.0,
        )

    except Exception as e:
        logger.error("Listening submit failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to save listening step")


@router.post("/complete", response_model=OnboardingCompleteResponse)
async def complete_onboarding(payload: OnboardingCompleteRequest):
    """
    Triggers the full onboarding scoring pipeline.
    Runs: Whisper ASR → pronunciation + fluency scoring → proficiency assignment.
    Updates users.proficiency_level + users.onboarding_completed.
    Returns assigned proficiency to frontend for redirect.
    """
    db = get_service_client()
    try:
        # Fetch all stored onboarding data
        row = (
            db.table("onboarding_responses")
            .select("*")
            .eq("user_id", payload.user_id)
            .single()
            .execute()
        )
        data = row.data

        if not data:
            raise HTTPException(status_code=404, detail="Onboarding data not found")

        # Run scoring agent
        result = await run_onboarding_scoring(
            user_id=payload.user_id,
            speaking_audio_url=data.get("speaking_audio_url"),
            speaking_duration_ms=data.get("speaking_duration_ms"),
            grammar_score=data.get("grammar_score", 0),
            listening_correct=data.get("listening_correct", False),
        )

        # Persist final result
        db.table("onboarding_responses").update(
            {
                "assigned_proficiency": result["proficiency_level"],
                "scoring_breakdown": result["scoring_breakdown"],
            }
        ).eq("user_id", payload.user_id).execute()

        # Update user
        db.table("users").update(
            {
                "proficiency_level": result["proficiency_level"],
                "onboarding_completed": True,
                "onboarding_step": "complete",
            }
        ).eq("id", payload.user_id).execute()

        # Seed speech_profile with initial scores
        db.table("speech_profiles").update(
            {
                "avg_pronunciation": result["scoring_breakdown"].get("pronunciation"),
                "avg_fluency": result["scoring_breakdown"].get("fluency"),
                "avg_grammar": result["scoring_breakdown"].get("grammar"),
            }
        ).eq("user_id", payload.user_id).execute()

        logger.info(
            "Onboarding complete",
            extra={
                "user_id": payload.user_id,
                "proficiency": result["proficiency_level"],
            },
        )

        return OnboardingCompleteResponse(
            user_id=payload.user_id,
            proficiency_level=result["proficiency_level"],
            scoring_breakdown=result["scoring_breakdown"],
            message=f"Assessment complete. You have been classified as {result['proficiency_level']}.",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Onboarding complete failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Onboarding scoring failed")