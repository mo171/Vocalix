# Vapi + Vocalix backend

## Two HTTP entry points (both required for the default setup)

| Purpose | Your URL | Configured in Vapi as |
|--------|----------|------------------------|
| **Server webhook** (lifecycle) | `POST /vapi/webhook` | Assistant **Server URL** (`server.url`) |
| **Custom LLM** (conversation) | `POST /vapi/llm` and/or `POST /vapi/llm/chat/completions` | Assistant **Model** → Custom LLM **URL** (often base `.../vapi/llm`; Vapi may append `/chat/completions`) |

Do **not** point both at the same path: the webhook expects event payloads (`message.type`), the LLM endpoint expects OpenAI-style `messages` + `call`.

## Environment

- `VAPI_WEBHOOK_SECRET` — optional; must match the `x-vapi-secret` header Vapi sends to `/vapi/webhook`.
- `VAPI_REALTIME_MODE` — default `custom_llm`:
  - `custom_llm`: user turns are handled only by `/vapi/llm` (recommended with Custom LLM in dashboard).
  - Any other value: `_handle_transcript` also runs the agent on `transcript` webhooks (avoid double-processing if Custom LLM is enabled).

## Dashboard checklist

1. **Server messages** for the assistant (or org) include **call-start** and **call-end**, or `sessions` rows will never be created/closed.
2. **Metadata** from the client must include `user_id` (required on `call-start`).
3. **session_type**: `tutor` vs `friendly` selects `run_tutor_turn` vs `run_friendly_turn` on the LLM path (also stored on `sessions.type`).

## Frontend assistants

- Tutor flows should use a **tutor** assistant id and `metadata.session_type: "tutor"`.
- Chat flows should use a **separate** friendly/chat assistant id when possible, and `metadata.session_type: "friendly"`.
