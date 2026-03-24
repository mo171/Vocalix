# Vapi + Vocalix backend

## Two HTTP entry points (both required for the default setup)

| Purpose | Your URL | Configured in Vapi as |
|--------|----------|------------------------|
| **Server webhook** (lifecycle) | `POST /vapi/webhook` | Assistant **Server URL** (`server.url`) |
| **Custom LLM** (conversation) | `POST /vapi/llm` and/or `POST /vapi/llm/chat/completions` | Assistant **Model** → Custom LLM **URL** (often base `.../vapi/llm`; Vapi may append `/chat/completions`) |

Do **not** point both at the same path: the webhook expects event payloads (`message.type`), the LLM endpoint expects OpenAI-style `messages` + `call`.

## VAPI Custom Function: End-Call Summary

Use this when VAPI provides a post-call summary and you want backend reports to consume it.

| Purpose | Your URL | Method |
|--------|----------|--------|
| Store end-call summary for report generation | `POST /vapi/functions/end-call-summary` | `POST` |

Optional helper endpoint:

| Purpose | Your URL | Method |
|--------|----------|--------|
| Fetch function description schema | `GET /vapi/functions/end-call-summary/description` | `GET` |

### Function description (copy-paste)

Name: `end-call-summary`

Description:
`Stores VAPI end-of-call summary for a completed tutor/IELTS session. The backend saves this summary for report generation context and retries the Inngest report pipeline only when previous enqueue failed.`

Input fields:
- `call_id` (string, required): VAPI call id
- `summary` (string or object, required): end-of-call summary content
- `metadata` (object, optional): extra call metadata (`user_id`, `session_type`)

### Request example

```json
{
  "call_id": "call_123",
  "summary": {
    "highlights": ["Spoke confidently on daily routine"],
    "errors": ["Past tense inconsistency"]
  },
  "metadata": {
    "user_id": "3a919de4-76dd-4d0f-bf2f-9e4427f5f4cf",
    "session_type": "tutor"
  }
}
```

### Response example

```json
{
  "status": "ok",
  "call_id": "call_123",
  "session_id": "c66be13f-69a8-4f95-9e2f-75757de8ef54",
  "summary_len": 122,
  "report_requeue": "not_needed"
}
```

`report_requeue` values:
- `not_needed`: session was already healthy or not eligible for requeue
- `queued`: session was in `report_enqueue_failed` and pipeline was requeued
- `failed`: requeue was attempted but event send failed

## Environment

- `VAPI_WEBHOOK_SECRET` — optional; must match the `x-vapi-secret` header Vapi sends to `/vapi/webhook`.
- `VAPI_REALTIME_MODE` — default `custom_llm`:
  - `custom_llm`: user turns are handled only by `/vapi/llm` (recommended with Custom LLM in dashboard).
  - Any other value: `_handle_transcript` also runs the agent on `transcript` webhooks (avoid double-processing if Custom LLM is enabled).

## Dashboard checklist

1. **Server messages** for the assistant (or org) include **call-start** and **call-end**, or `sessions` rows will never be created/closed.
2. **Metadata** from the client must include `user_id` (required on `call-start`).
3. **session_type**: `tutor` vs `friendly` selects `run_tutor_turn` vs `run_friendly_turn` on the LLM path (also stored on `sessions.type`).
4. If you use VAPI post-call analysis, wire custom function call to `POST /vapi/functions/end-call-summary`.

## Frontend assistants

- Tutor flows should use a **tutor** assistant id and `metadata.session_type: "tutor"`.
- Chat flows should use a **separate** friendly/chat assistant id when possible, and `metadata.session_type: "friendly"`.

## Canonical assistant model config (Custom LLM)

Use this in Vapi assistant dashboard/model settings for tutor sessions:

```json
{
  "model": {
    "provider": "custom-llm",
    "url": "https://<public-backend>/vapi/llm",
    "model": "vocalix-tutor-v1"
  },
  "server": {
    "url": "https://<public-backend>/vapi/webhook"
  }
}
```

Note: Vapi may append `/chat/completions` to the model URL automatically; this backend supports both `/vapi/llm` and `/vapi/llm/chat/completions`.
