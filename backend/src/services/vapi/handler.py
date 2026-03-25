from datetime import datetime, timezone
import os
import json
import re
from src.lib.supabase import get_service_client
from src.lib.inngest import send_event
from src.services.vapi.session_state import (
    get_session_state,
    set_session_state,
    clear_session_state,
)
from src.lib.logger import get_logger
from src.agents.tutor_agent import run_tutor_turn
from src.agents.friendly_agent import run_friendly_turn

logger = get_logger(__name__)


def _get_vapi_call_id(message: dict) -> str | None:
    call = message.get("call", {}) if isinstance(message, dict) else {}
    if not isinstance(call, dict):
        call = {}

    return (
        call.get("id")
        or call.get("callId")
        or call.get("call_id")
        or message.get("callId")
        or message.get("call_id")
        or message.get("id")
    )


def _parse_iso_datetime(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


async def handle_vapi_event(event_type: str, message: dict) -> dict | None:
    handlers = {
        "call-start":         _handle_call_start,
        "call-end":           _handle_call_end,
        "transcript":         _handle_transcript,
        "status-update":      _handle_status_update,
        "conversation-update": _handle_status_update,
        "end-of-call-report": _handle_end_of_call_report,
        "speech-update":      _handle_status_update,
        "hang":               _handle_status_update,
    }
    handler = handlers.get(event_type)
    if not handler:
        logger.warning("Unhandled VAPI event", extra={"type": event_type})
        return {"status": "ignored"}
    return await handler(message)


async def _handle_call_start(message: dict) -> dict:
    db = get_service_client()
    call         = message.get("call", {})
    vapi_call_id = _get_vapi_call_id(message)
    assistant_id = call.get("assistantId", "")
    metadata     = _extract_metadata(message)
    user_id      = metadata.get("user_id")

    logger.info(
        "[TRACE] _handle_call_start entered",
        extra={
            "vapi_call_id": vapi_call_id,
            "assistant_id": assistant_id,
            "metadata_keys": list(metadata.keys()) if isinstance(metadata, dict) else [],
        },
    )

    if not vapi_call_id:
        logger.error(
            "Missing VAPI call id in call-start",
            extra={"user_id": user_id, "assistant_id": assistant_id},
        )
        return {"status": "error", "reason": "missing vapi_call_id"}

    if not user_id:
        logger.error(
            "No user_id in VAPI metadata",
            extra={"vapi_call_id": vapi_call_id},
        )
        return {"status": "error", "reason": "missing user_id"}

    session_type = metadata.get("session_type") or _resolve_session_type(assistant_id)
    selected_topics = _extract_selected_topics(metadata)

    try:
        logger.info(
            "[TRACE] inserting session row from call-start",
            extra={"vapi_call_id": vapi_call_id, "user_id": user_id, "session_type": session_type},
        )
        result = (
            db.table("sessions")
            .insert({
                "user_id":        user_id,
                "type":           session_type,
                "agent_type":     f"{session_type}_agent",
                "vapi_call_id":   vapi_call_id,
                "vapi_call_data": call,
                "status":         "active",
            })
            .execute()
        )
    except Exception as e:
        logger.error(
            "Session insert failed",
            extra={
                "vapi_call_id": vapi_call_id,
                "user_id": user_id,
                "error": str(e),
            },
        )
        return {"status": "error", "reason": "session_insert_failed"}
    if not result.data:
        logger.error(
            "Session insert returned no data",
            extra={"vapi_call_id": vapi_call_id, "user_id": user_id},
        )
        return {"status": "error", "reason": "session_insert_failed"}

    session_id = result.data[0]["id"]

    # Fetch proficiency
    proficiency = "beginner"
    try:
        user_result = (
            db.table("users")
            .select("proficiency_level")
            .eq("id", user_id)
            .single()
            .execute()
        )
        proficiency = (user_result.data or {}).get("proficiency_level", "beginner")
    except Exception as e:
        logger.warning(
            "Falling back to default proficiency",
            extra={"user_id": user_id, "error": str(e)},
        )

    await set_session_state(session_id, {
        "session_id":        session_id,
        "user_id":           user_id,
        "session_type":      session_type,
        "proficiency_level": proficiency,
        "turn_index":        0,
        "message_history":   [],
        "agenda_items":      [],
        "session_focus":     "",
        "weak_areas":        [],
        "current_agenda_index": 0,
        "current_goal":      "",
        "retry_required":    False,
        "retry_attempt":     0,
        "retry_success_count": 0,
        "last_corrected_sentence": None,
        "last_error_type":   None,
        "retry_targets": [],
        "last_explained_rules": [],
        "confusion_level": 0,
        "selected_topics": selected_topics,
        "agenda_override_source": "user" if selected_topics else "auto",
        "session_phase": "warmup",
        "phase_turn_budget": 0,
        "concept_plan": [],
        "concept_progress": {},
        "retry_block_active": False,
        "practice_queue": [],
        "reinforcement_log": [],
    })

    logger.info(
        "Session created",
        extra={
            "session_id":   session_id,
            "user_id":      user_id,
            "session_type": session_type,
        },
    )
    return {"status": "ok", "session_id": session_id}


async def _handle_call_end(message: dict) -> dict:
    db = get_service_client()
    call         = message.get("call", {})
    metadata     = _extract_metadata(message)
    vapi_call_id = _get_vapi_call_id(message)
    ended_reason = message.get("endedReason", "unknown")

    logger.info(
        "[TRACE] _handle_call_end entered",
        extra={
            "vapi_call_id": vapi_call_id,
            "ended_reason": ended_reason,
            "metadata_keys": list(metadata.keys()) if isinstance(metadata, dict) else [],
        },
    )

    if not vapi_call_id:
        logger.warning(
            "Call-end missing vapi_call_id",
            extra={"ended_reason": ended_reason},
        )
        return {"status": "ok"}

    result = (
        db.table("sessions")
        .select("id, user_id, started_at, type")
        .eq("vapi_call_id", vapi_call_id)
        .maybe_single()
        .execute()
    )
    session = result.data

    if not session:
        logger.error(
            "Call-end session lookup failed (strict mode: no fallback)",
            extra={"vapi_call_id": vapi_call_id},
        )
        return {"status": "error", "reason": "session_not_found", "vapi_call_id": vapi_call_id}

    session_id   = session["id"]
    ended_at     = datetime.now(timezone.utc)
    started_at   = _parse_iso_datetime(session.get("started_at"))
    duration_sec = int((ended_at - started_at).total_seconds())

    # Aggregate scores (only for tutor/ielts — friendly has none)
    scores_result = (
        db.table("turn_scores")
        .select("pronunciation, fluency, grammar, vocabulary")
        .eq("session_id", session_id)
        .execute()
    )
    agg = _compute_aggregate_scores(scores_result.data or [])

    db.table("sessions").update({
        "status":           "processing",
        "ended_at":         ended_at.isoformat(),
        "duration_seconds": duration_sec,
        **agg,
    }).eq("id", session_id).execute()
    logger.info(
        "[TRACE] session moved to processing on call-end",
        extra={"session_id": session_id, "vapi_call_id": vapi_call_id, "duration_sec": duration_sec},
    )

    # Clean up session state
    await clear_session_state(session_id)

    # Fire post-processing pipeline
    try:
        logger.info(
            "[TRACE] sending Inngest session.ended from call-end",
            extra={"session_id": session_id, "vapi_call_id": vapi_call_id},
        )
        await send_event("session.ended", {
            "session_id":       session_id,
            "user_id":          session["user_id"],
            "session_type":     session["type"],
            "ended_reason":     ended_reason,
            "duration_seconds": duration_sec,
            "vapi_call_id":     session.get("vapi_call_id") or vapi_call_id,
        })
    except Exception as e:
        current = (
            db.table("sessions")
            .select("vapi_call_data")
            .eq("id", session_id)
            .maybe_single()
            .execute()
        )
        call_data = (current.data or {}).get("vapi_call_data") or {}
        if not isinstance(call_data, dict):
            call_data = {"raw": str(call_data)}
        call_data["report_enqueue_error"] = {
            "message": str(e),
            "time": datetime.now(timezone.utc).isoformat(),
        }

        db.table("sessions").update({
            "status": "error",
            "vapi_call_data": call_data,
        }).eq("id", session_id).execute()

        logger.error(
            "Failed to enqueue session.ended",
            extra={"session_id": session_id, "error": str(e)},
        )

    logger.info(
        "Session closed",
        extra={
            "session_id":    session_id,
            "duration_sec":  duration_sec,
            "type":          session["type"],
            "vapi_call_id":  session.get("vapi_call_id") or vapi_call_id,
            "ended_reason":  ended_reason,
        },
    )
    return {"status": "ok", "session_id": session_id}


async def _handle_transcript(message: dict) -> dict | None:
    if os.getenv("VAPI_REALTIME_MODE", "custom_llm") == "custom_llm":
        logger.debug("Ignoring transcript webhook while custom_llm mode is active")
        return None

    role            = message.get("role")
    transcript_type = message.get("transcriptType")
    transcript      = message.get("transcript", "").strip()

    if role != "user" or transcript_type != "final" or not transcript:
        return None

    vapi_call_id = _get_vapi_call_id(message)
    if not vapi_call_id:
        logger.warning("Transcript missing vapi_call_id")
        return None

    db = get_service_client()
    session_result = (
        db.table("sessions")
        .select("id, user_id")
        .eq("vapi_call_id", vapi_call_id)
        .maybe_single()
        .execute()
    )
    if not session_result.data:
        logger.warning(
            "Transcript session lookup failed",
            extra={"vapi_call_id": vapi_call_id},
        )
        return None

    session    = session_result.data
    session_id = session["id"]

    state = await get_session_state(session_id)
    if not state:
        logger.warning(
            "Session state not found",
            extra={"session_id": session_id},
        )
        return None

    session_type = state.get("session_type", "friendly")
    turn_index   = state.get("turn_index", 0)
    history      = state.get("message_history", [])

    # ── Route to correct agent ──
    if session_type == "tutor":
        
        result = await run_tutor_turn(
            session_id=session_id,
            user_id=state["user_id"],
            proficiency_level=state["proficiency_level"],
            user_transcript=transcript,
            turn_index=turn_index,
            message_history=history,
            agenda_items=state.get("agenda_items", []),
            session_focus=state.get("session_focus", ""),
            weak_areas=state.get("weak_areas", []),
            current_agenda_index=state.get("current_agenda_index", 0),
            current_goal=state.get("current_goal", ""),
            retry_required=state.get("retry_required", False),
            retry_attempt=state.get("retry_attempt", 0),
            retry_success_count=state.get("retry_success_count", 0),
            last_corrected_sentence=state.get("last_corrected_sentence"),
            last_error_type=state.get("last_error_type"),
            retry_targets=state.get("retry_targets", []),
            last_explained_rules=state.get("last_explained_rules", []),
            confusion_level=state.get("confusion_level", 0),
            selected_topics=state.get("selected_topics", []),
            agenda_override_source=state.get("agenda_override_source", "auto"),
            session_phase=state.get("session_phase", "warmup"),
            phase_turn_budget=state.get("phase_turn_budget", 0),
            concept_plan=state.get("concept_plan", []),
            concept_progress=state.get("concept_progress", {}),
            retry_block_active=state.get("retry_block_active", False),
            practice_queue=state.get("practice_queue", []),
            reinforcement_log=state.get("reinforcement_log", []),
            defer_post_processing=True,
        )

    elif session_type == "friendly":
       
        result = await run_friendly_turn(
            session_id=session_id,
            user_id=state["user_id"],
            user_transcript=transcript,
            turn_index=turn_index,
            message_history=history,
        )

    elif session_type == "ielts":
        # Phase 8
        result = {
            "assistant_response": "IELTS agent — coming in Phase 8.",
            "messages": history,
        }

    else:
        result = {
            "assistant_response": "",
            "messages": history,
        }

    # Update session state
    await set_session_state(session_id, {
        **state,
        "turn_index":      turn_index + 1,
        "message_history": result.get("messages", history),
        "agenda_items": result.get("agenda_items", state.get("agenda_items", [])),
        "session_focus": result.get("session_focus", state.get("session_focus", "")),
        "weak_areas": result.get("weak_areas", state.get("weak_areas", [])),
        "current_agenda_index": result.get("current_agenda_index", state.get("current_agenda_index", 0)),
        "current_goal": result.get("current_goal", state.get("current_goal", "")),
        "retry_required": result.get("retry_required", state.get("retry_required", False)),
        "retry_attempt": result.get("retry_attempt", state.get("retry_attempt", 0)),
        "retry_success_count": result.get("retry_success_count", state.get("retry_success_count", 0)),
        "last_corrected_sentence": result.get("last_corrected_sentence", state.get("last_corrected_sentence")),
        "last_error_type": result.get("last_error_type", state.get("last_error_type")),
        "retry_targets": result.get("retry_targets", state.get("retry_targets", [])),
        "last_explained_rules": result.get("last_explained_rules", state.get("last_explained_rules", [])),
        "confusion_level": result.get("confusion_level", state.get("confusion_level", 0)),
        "selected_topics": result.get("selected_topics", state.get("selected_topics", [])),
        "agenda_override_source": result.get("agenda_override_source", state.get("agenda_override_source", "auto")),
        "session_phase": result.get("session_phase", state.get("session_phase", "warmup")),
        "phase_turn_budget": result.get("phase_turn_budget", state.get("phase_turn_budget", 0)),
        "concept_plan": result.get("concept_plan", state.get("concept_plan", [])),
        "concept_progress": result.get("concept_progress", state.get("concept_progress", {})),
        "retry_block_active": result.get("retry_block_active", state.get("retry_block_active", False)),
        "practice_queue": result.get("practice_queue", state.get("practice_queue", [])),
        "reinforcement_log": result.get("reinforcement_log", state.get("reinforcement_log", [])),
    })

    return {
        "type":        "correction" if result.get("correction") else "response",
        "response":    result.get("assistant_response", ""),
        "correction":  result.get("correction"),
        "explanation": result.get("explanation"),
        "scores":      result.get("scores", {}),
    }


async def _handle_status_update(message: dict) -> dict:
    db = get_service_client()
    vapi_call_id = _get_vapi_call_id(message)
    status = message.get("status")
    metadata = _extract_metadata(message)
    user_id = metadata.get("user_id")
    call = message.get("call", {}) if isinstance(message, dict) else {}
    assistant_id = call.get("assistantId", "") if isinstance(call, dict) else ""

    logger.info(
        "VAPI status update",
        extra={
            "status": status,
            "event_type": message.get("type"),
            "vapi_call_id": vapi_call_id,
            "metadata_keys": list(metadata.keys()) if isinstance(metadata, dict) else [],
        },
    )

    # If call-start wasn't delivered, bootstrap session from in-progress status update.
    if status == "in-progress" and vapi_call_id and user_id:
        existing = (
            db.table("sessions")
            .select("id")
            .eq("vapi_call_id", vapi_call_id)
            .maybe_single()
            .execute()
        )
        existing_row = existing.data if existing and existing.data else None
        if not existing_row:
            session_type = metadata.get("session_type") or _resolve_session_type(assistant_id)
            try:
                created = (
                    db.table("sessions")
                    .insert({
                        "user_id": user_id,
                        "type": session_type,
                        "agent_type": f"{session_type}_agent",
                        "vapi_call_id": vapi_call_id,
                        "vapi_call_data": call if isinstance(call, dict) else {},
                        "status": "active",
                    })
                    .execute()
                )
                created_rows = created.data if created and created.data else []
                if created_rows:
                    logger.warning(
                        "Bootstrapped session from status-update",
                        extra={"session_id": created_rows[0].get("id"), "vapi_call_id": vapi_call_id},
                    )
            except Exception as e:
                logger.error(
                    "Failed to bootstrap session from status-update",
                    extra={"vapi_call_id": vapi_call_id, "error": str(e)},
                )

    return {"status": "ok"}


async def _handle_end_of_call_report(message: dict) -> dict:
    db = get_service_client()
    call = message.get("call", {})
    metadata = _extract_metadata(message)
    vapi_call_id = _get_vapi_call_id(message)
    logger.info(
        "[TRACE] _handle_end_of_call_report entered",
        extra={
            "vapi_call_id": vapi_call_id,
            "has_call": isinstance(call, dict),
            "metadata_keys": list(metadata.keys()) if isinstance(metadata, dict) else [],
        },
    )

    if not vapi_call_id:
        logger.warning("End of call report missing vapi_call_id")
        return {"status": "error", "reason": "missing_vapi_call_id"}

    session_result = (
        db.table("sessions")
        .select("id, user_id, type, status, started_at, duration_seconds, vapi_call_data, vapi_call_id")
        .eq("vapi_call_id", vapi_call_id)
        .maybe_single()
        .execute()
    )
    session = session_result.data if session_result else None

    if not session:
        session = _resolve_session_for_end_report(
            db=db,
            metadata=metadata,
            vapi_call_id=vapi_call_id,
        )
        if session:
            logger.warning(
                "End-of-call-report resolved via fallback",
                extra={"session_id": session.get("id"), "vapi_call_id": vapi_call_id},
            )

    if not session:
        logger.error(
            "End of call report could not resolve session (strict mode: no fallback)",
            extra={"vapi_call_id": vapi_call_id},
        )
        return {"status": "error", "reason": "session_not_found", "vapi_call_id": vapi_call_id}

    if not session.get("vapi_call_id") and vapi_call_id:
        db.table("sessions").update({"vapi_call_id": vapi_call_id}).eq("id", session["id"]).execute()
        session["vapi_call_id"] = vapi_call_id

    summary = _extract_summary_payload(message)
    transcript = _extract_transcript_payload(message)
    recording_url = _extract_recording_url(message)
    ended_reason = (
        message.get("endedReason")
        or call.get("endedReason")
        or "unknown"
    )

    call_data = session.get("vapi_call_data") or {}
    if not isinstance(call_data, dict):
        call_data = {"raw": str(call_data)}

    if isinstance(call, dict) and call:
        call_data.update(call)

    if isinstance(metadata, dict) and metadata:
        existing_meta = call_data.get("metadata") if isinstance(call_data.get("metadata"), dict) else {}
        call_data["metadata"] = {**existing_meta, **metadata}

    call_data["end_of_call_report"] = {
        "summary": summary,
        "transcript": transcript,
        "recording_url": recording_url,
        "ended_reason": ended_reason,
        "received_at": datetime.now(timezone.utc).isoformat(),
        "message_type": message.get("type"),
    }

    ended_at = _parse_iso_datetime(call.get("endedAt"))
    started_at = _parse_iso_datetime(session.get("started_at"))
    duration_sec = session.get("duration_seconds")
    if duration_sec is None:
        duration_sec = int((ended_at - started_at).total_seconds()) if ended_at >= started_at else 0

    previous_status = session.get("status")
    update_payload = {
        "vapi_call_data": call_data,
        "ended_at": ended_at.isoformat(),
        "duration_seconds": duration_sec,
    }
    if previous_status in (None, "active", "error"):
        update_payload["status"] = "processing"

    db.table("sessions").update(update_payload).eq("id", session["id"]).execute()
    logger.info(
        "[TRACE] end-of-call-report persisted to session",
        extra={"session_id": session["id"], "vapi_call_id": vapi_call_id, "previous_status": previous_status},
    )

    report_exists = (
        db.table("session_reports")
        .select("id")
        .eq("session_id", session["id"])
        .maybe_single()
        .execute()
    )
    report_exists = report_exists.data if report_exists else None

    should_enqueue = (
        not report_exists
        and (session.get("type") in ("tutor", "ielts"))
        and (previous_status in ("active", "error", "processing"))
    )

    enqueue_status = "not_needed"
    if should_enqueue:
        try:
            logger.info(
                "[TRACE] sending Inngest session.ended from end-of-call-report",
                extra={"session_id": session["id"], "vapi_call_id": vapi_call_id},
            )
            await send_event("session.ended", {
                "session_id": session["id"],
                "user_id": session["user_id"],
                "session_type": session["type"],
                "ended_reason": ended_reason,
                "duration_seconds": duration_sec,
                "vapi_call_id": session.get("vapi_call_id") or vapi_call_id,
            })
            enqueue_status = "queued"
        except Exception as e:
            call_data["report_enqueue_error"] = {
                "message": str(e),
                "time": datetime.now(timezone.utc).isoformat(),
            }
            db.table("sessions").update({
                "status": "error",
                "vapi_call_data": call_data,
            }).eq("id", session["id"]).execute()

            enqueue_status = "failed"
            logger.error(
                "Failed to enqueue session.ended from end-of-call-report",
                extra={"session_id": session["id"], "error": str(e)},
            )

    logger.info(
        "End of call report received",
        extra={
            "vapi_call_id": vapi_call_id,
            "session_id": session["id"],
            "summary_len": len(summary),
            "transcript_len": len(transcript),
            "enqueue_status": enqueue_status,
        },
    )
    return {"status": "ok", "session_id": session["id"], "enqueue_status": enqueue_status}


def _extract_summary_payload(payload: dict) -> str:
    call = payload.get("call", {}) if isinstance(payload, dict) else {}
    analysis = call.get("analysis", {}) if isinstance(call, dict) else {}
    artifact = call.get("artifact", {}) if isinstance(call, dict) else {}

    summary = (
        payload.get("summary")
        or payload.get("summaryText")
        or payload.get("report")
        or payload.get("analysis")
        or analysis.get("summary")
        or analysis.get("summaryText")
        or payload.get("artifact", {}).get("summary")
        or artifact.get("summary")
        or payload.get("artifact", {}).get("transcript")
        or artifact.get("transcript")
    )

    if summary is None:
        return ""
    if isinstance(summary, str):
        return summary.strip()

    try:
        return json.dumps(summary, ensure_ascii=True)
    except Exception:
        return str(summary)


def _extract_transcript_payload(payload: dict) -> str:
    call = payload.get("call", {}) if isinstance(payload, dict) else {}
    artifact = call.get("artifact", {}) if isinstance(call, dict) else {}
    transcript = (
        payload.get("transcript")
        or payload.get("artifact", {}).get("transcript")
        or artifact.get("transcript")
    )
    if transcript is None:
        return ""
    if isinstance(transcript, str):
        return transcript.strip()
    try:
        return json.dumps(transcript, ensure_ascii=True)
    except Exception:
        return str(transcript)


def _extract_recording_url(payload: dict) -> str | None:
    call = payload.get("call", {}) if isinstance(payload, dict) else {}
    artifact = call.get("artifact", {}) if isinstance(call, dict) else {}
    recording_url = (
        payload.get("recordingUrl")
        or payload.get("artifact", {}).get("recordingUrl")
        or artifact.get("recordingUrl")
    )
    if recording_url is None:
        return None
    return str(recording_url)


def _resolve_session_type(assistant_id: str) -> str:
    aid = assistant_id.lower()
    if "tutor"   in aid: return "tutor"
    if "ielts"   in aid: return "ielts"
    if "friendly" in aid or "chat" in aid or "buddy" in aid: return "friendly"
    logger.warning(
        "Unknown assistant id, defaulting to friendly",
        extra={"assistant_id": assistant_id},
    )
    return "friendly"


def _compute_aggregate_scores(scores: list[dict]) -> dict:
    if not scores:
        return {}

    def avg(key: str) -> float | None:
        vals = [s[key] for s in scores if s.get(key) is not None]
        return round(sum(vals) / len(vals), 2) if vals else None

    return {
        "avg_pronunciation": avg("pronunciation"),
        "avg_fluency":       avg("fluency"),
        "avg_grammar":       avg("grammar"),
        "avg_vocabulary":    avg("vocabulary"),
    }


def _extract_metadata(message: dict) -> dict:
    if not isinstance(message, dict):
        return {}

    call = message.get("call", {})
    if not isinstance(call, dict):
        call = {}

    metadata: dict = {}
    candidates = [
        message.get("metadata"),
        call.get("metadata"),
        message.get("assistantOverrides", {}).get("metadata") if isinstance(message.get("assistantOverrides"), dict) else None,
        call.get("assistantOverrides", {}).get("metadata") if isinstance(call.get("assistantOverrides"), dict) else None,
    ]

    for candidate in candidates:
        if isinstance(candidate, dict):
            metadata.update(candidate)

    return metadata


def _extract_selected_topics(metadata: dict) -> list[str]:
    if not isinstance(metadata, dict):
        return []

    raw = metadata.get("selected_topics") or metadata.get("agenda_topics") or metadata.get("agenda")
    if isinstance(raw, str):
        return [p.strip() for p in re.split(r"[,|]", raw) if p and p.strip()]
    if isinstance(raw, list):
        return [str(item).strip() for item in raw if str(item).strip()]
    return []


def _resolve_session_for_end_report(db, metadata: dict, vapi_call_id: str) -> dict | None:
    route_session_id = metadata.get("route_session_id") if isinstance(metadata, dict) else None
    if route_session_id:
        by_route = (
            db.table("sessions")
            .select("id, user_id, type, status, started_at, duration_seconds, vapi_call_data, vapi_call_id")
            .contains("vapi_call_data", {"metadata": {"route_session_id": route_session_id}})
            .order("started_at", desc=True)
            .limit(1)
            .execute()
        )
        route_rows = by_route.data or []
        if route_rows:
            return route_rows[0]

    user_id = metadata.get("user_id") if isinstance(metadata, dict) else None
    if user_id:
        by_user = (
            db.table("sessions")
            .select("id, user_id, type, status, started_at, duration_seconds, vapi_call_data, vapi_call_id")
            .eq("user_id", user_id)
            .order("started_at", desc=True)
            .limit(5)
            .execute()
        )
        user_rows = by_user.data or []
        if user_rows:
            for row in user_rows:
                if row.get("status") in ("active", "processing", "error"):
                    return row

    # Last resort: attempt exact route id as primary key if frontend path id was a real session id.
    if route_session_id:
        by_id = (
            db.table("sessions")
            .select("id, user_id, type, status, started_at, duration_seconds, vapi_call_data, vapi_call_id")
            .eq("id", route_session_id)
            .maybe_single()
            .execute()
        )
        return by_id.data if by_id else None

    return None