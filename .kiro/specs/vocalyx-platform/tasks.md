# Implementation Plan: Vocalyx Platform

## Overview

Incremental implementation starting with project scaffolding, database, auth, then building each feature module (Onboarding → English Tutor → Friendly Bot → AudioWorkbench → IELTS → Dashboard/Progress). Property-based tests use **Hypothesis** (Python backend) and **fast-check** (frontend). Unit tests use **pytest** (backend) and **Vitest** (frontend).

---

## Tasks

- [ ] 1. Project scaffolding and environment setup
  - Initialize Next.js 14 (App Router) project in `frontend/` with TypeScript and Tailwind CSS
  - Initialize FastAPI project in `backend/` with `pyproject.toml`, virtual environment, and folder structure (`routers/`, `services/`, `models/`, `agents/`, `tests/`)
  - Add shadcn/ui, Zustand, TanStack Query, Supabase JS client to frontend
  - Add FastAPI, SQLAlchemy (async), Supabase Python client, Hypothesis, pytest, python-dotenv to backend
  - Create `.env.example` files for both frontend and backend listing all required environment variables
  - _Requirements: 9.1_

- [ ] 2. Database schema setup
  - [ ] 2.1 Write and apply Supabase SQL migrations for all tables
    - Create all enums: `proficiency_level`, `subscription_status`, `session_type`, `session_status`, `task_category`
    - Create tables: `users`, `speech_profiles`, `sessions`, `session_scores`, `session_reports`, `daily_tasks`, `workbench_recordings`, `workbench_words`, `subscriptions`, `notifications`
    - Add all indexes and CHECK constraints as defined in the design
    - _Requirements: 1.3, 2.7, 4.2, 5.3, 6.1–6.4_

  - [ ]* 2.2 Write property test for score CHECK constraints
    - **Property 2: Speech scores are bounded**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4**
    - Generate random float values; verify DB rejects values outside [0, 100] and accepts values inside

- [ ] 3. Authentication and user management
  - [ ] 3.1 Integrate Clerk auth middleware in FastAPI
    - Validate Clerk JWT on all protected routes
    - Extract `user_id` from token and attach to request context
    - _Requirements: 8.1, 8.3_

  - [ ] 3.2 Implement `POST /api/v1/auth/livekit-token` endpoint
    - Accept `room_name` and `session_type` in request body
    - Generate and return a LiveKit access token using LiveKit Python SDK
    - _Requirements: 9.1_

  - [ ] 3.3 Implement user creation webhook handler
    - On Clerk `user.created` event, insert row into `users` table and create empty `speech_profiles` row
    - _Requirements: 8.4_

  - [ ]* 3.4 Write property test for new user speech profile initialization
    - **Property: New user speech profile is empty**
    - **Validates: Requirements 8.4**
    - For any newly created user, assert `weak_phonemes`, `fluency_trend`, `vocabulary_gaps`, `mti_patterns` are all empty arrays

  - [ ] 3.5 Implement subscription gate middleware
    - For protected feature endpoints, check `users.subscription_status = 'active'`; return 403 with `upgrade_required: true` if not
    - _Requirements: 8.3, 10.2, 10.3_

  - [ ]* 3.6 Write property test for subscription gate enforcement
    - **Property 9: Subscription gate enforcement**
    - **Validates: Requirements 10.3, 8.3**
    - Generate random user states (expired, trial, unauthenticated); assert all return 401 or 403 on premium endpoints

- [ ] 4. Checkpoint — Ensure auth, DB, and token endpoints pass all tests

- [ ] 5. Scoring Engine
  - [ ] 5.1 Implement ASR service wrapper
    - Wrap Whisper Large v3 (via HuggingFace or OpenAI API) for high-accuracy transcription
    - Wrap Deepgram Nova for low-latency streaming transcription
    - Return word-level timestamps from both providers
    - _Requirements: 6.1, 6.2_

  - [ ] 5.2 Implement phoneme alignment service
    - Integrate MFA or Wav2Vec2 phoneme model to map words → phonemes with timestamps
    - _Requirements: 6.1_

  - [ ] 5.3 Implement pronunciation scorer
    - Use fine-tuned Wav2Vec2 to score each phoneme; aggregate to word-level score (0–100)
    - _Requirements: 6.1_

  - [ ] 5.4 Implement fluency scorer
    - Compute speech rate (words per minute), filler word frequency, and pause duration from word timestamps
    - Return fluency score (0–100)
    - _Requirements: 6.2_

  - [ ] 5.5 Implement grammar and vocabulary scorers
    - Send ASR transcript to LLM (GPT-4 / Claude) with structured prompt to return grammar score and vocabulary score (0–100)
    - _Requirements: 6.3, 6.4_

  - [ ] 5.6 Implement `ScoringEngine.score(audio_bytes)` orchestrator
    - Validate audio duration ≥ 2 seconds; return validation error if not
    - Run ASR → phoneme alignment → all four scorers
    - Return `SpeechScores` dict with all four scores
    - _Requirements: 6.5, 6.6_

  - [ ]* 5.7 Write property test for scoring engine minimum duration guard
    - **Property 10: Scoring engine minimum duration guard**
    - **Validates: Requirements 6.6**
    - Generate audio bytes of random duration < 2 seconds; assert engine returns validation error and no scores

  - [ ]* 5.8 Write property test for speech scores bounded
    - **Property 2: Speech scores are bounded**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4**
    - Generate random valid audio inputs; assert all four returned scores are in [0, 100]

- [ ] 6. Checkpoint — Ensure Scoring Engine tests pass

- [ ] 7. Onboarding assessment
  - [ ] 7.1 Implement `POST /api/v1/onboarding/assess` endpoint
    - Accept multipart audio file
    - Validate audio duration ≥ 3 seconds; return 422 if not
    - Run `ScoringEngine.score()` on submitted audio
    - Classify proficiency level based on composite score thresholds
    - Update `users.proficiency_level` and `users.onboarding_completed = true`
    - Return `{ proficiency_level, scores }`
    - _Requirements: 1.1, 1.2, 1.3, 1.5_

  - [ ]* 7.2 Write property test for proficiency level validity
    - **Property 1: Proficiency level is always a valid category**
    - **Validates: Requirements 1.3**
    - Generate random valid audio inputs; assert returned `proficiency_level` is one of `['beginner', 'novice', 'professional']`

  - [ ] 7.3 Build `/onboarding` frontend page
    - Paragraph display, MediaRecorder audio capture, submit button
    - Call `POST /api/v1/onboarding/assess`; redirect to `/dashboard` on success
    - Show re-record prompt if API returns duration error
    - _Requirements: 1.1, 1.5_

- [ ] 8. Sessions API
  - [ ] 8.1 Implement `POST /api/v1/sessions` endpoint
    - Create a LiveKit room via LiveKit server API
    - Insert session row into `sessions` table
    - Return `{ session_id, room_name, livekit_token }`
    - _Requirements: 9.1_

  - [ ] 8.2 Implement `PATCH /api/v1/sessions/{session_id}/end` endpoint
    - Set `sessions.status = 'completed'` and `ended_at = NOW()`
    - Trigger Inngest background job for post-session processing
    - _Requirements: 7.2_

  - [ ] 8.3 Implement `GET /api/v1/sessions` and `GET /api/v1/sessions/{session_id}` endpoints
    - Return session list filtered by user and optional type query param
    - _Requirements: 2.1_

- [ ] 9. English Tutor agent
  - [ ] 9.1 Implement `GET /api/v1/tutor/availability` endpoint
    - Query `sessions` for completed tutor sessions in the current calendar week for the user
    - Return `{ available: bool, next_available_at: ISO8601 }`
    - _Requirements: 2.1, 2.9_

  - [ ]* 9.2 Write property test for weekly tutor session limit
    - **Property 4: Weekly tutor session limit**
    - **Validates: Requirements 2.1, 2.9**
    - Generate random users with a completed tutor session this week; assert availability returns `false` with a future `next_available_at`

  - [ ] 9.3 Implement EnglishTutorGraph (LangGraph)
    - Nodes: `listen_and_transcribe` (Deepgram streaming), `detect_errors` (LLM), `generate_correction` (GPT-4/Claude + ElevenLabs TTS), `score_turn` (ScoringEngine), `generate_report` (LLM → session report)
    - Maintain conversation state across turns within the session
    - _Requirements: 2.2, 2.3, 2.4, 2.5, 2.6_

  - [ ] 9.4 Implement session report generation
    - After session ends, LLM generates `improvement_phrases`, `vocabulary_suggestions`
    - Generate exactly 3 `daily_tasks`, one per category
    - Insert into `session_reports` and `daily_tasks` tables
    - _Requirements: 2.7, 2.8_

  - [ ]* 9.5 Write property test for daily task category coverage
    - **Property 3: Daily task category coverage**
    - **Validates: Requirements 2.7, 2.8**
    - Generate random session report inputs; assert exactly 3 tasks with one per category

  - [ ] 9.6 Build `/tutor` frontend page
    - LiveKit room join using `VoiceSession` component
    - Check availability via `GET /api/v1/tutor/availability`; show next-available date if unavailable
    - Real-time audio visualizer, connection status indicator
    - _Requirements: 2.1, 2.2, 9.3_

  - [ ] 9.7 Build `/tutor/report/[sessionId]` frontend page
    - Fetch and display session report: improvement phrases, vocabulary, 3 daily tasks
    - _Requirements: 2.7_

- [ ] 10. Checkpoint — Ensure Tutor agent and report tests pass

- [ ] 11. Friendly Bot agent
  - [ ] 11.1 Implement FriendlyBotGraph (LangGraph)
    - Nodes: `listen_and_transcribe`, `generate_response` (GPT-4/Claude), `speak_response` (ElevenLabs), `update_speech_profile`
    - Maintain full conversation context within session
    - On session end, update `speech_profiles` row for the user
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [ ]* 11.2 Write property test for speech profile update after session
    - **Property 8: Speech profile updated after session**
    - **Validates: Requirements 7.2, 3.5**
    - For any completed session, assert `speech_profiles.last_updated > sessions.started_at`

  - [ ] 11.3 Build `/chat` frontend page
    - LiveKit room join, audio visualizer, end session button
    - _Requirements: 3.1, 3.2, 9.3_

- [ ] 12. AudioWorkbench
  - [ ] 12.1 Implement `POST /api/v1/workbench/analyze` endpoint
    - Accept multipart audio file
    - Run ASR (Whisper) to get word-level timestamps
    - Run pronunciation scorer per word
    - Compute overall sentence score
    - Insert into `workbench_recordings` and `workbench_words` tables
    - Return full `WorkbenchRecording` with words
    - _Requirements: 4.1, 4.2, 4.3, 4.4_

  - [ ]* 12.2 Write property test for word score completeness
    - **Property 5: AudioWorkbench word score completeness**
    - **Validates: Requirements 4.1, 4.2**
    - Generate random audio inputs with speech; assert `len(word_scores) == len(transcript)` and each score is in [0, 100]

  - [ ]* 12.3 Write property test for timestamp ordering
    - **Property 6: AudioWorkbench timestamp ordering**
    - **Validates: Requirements 4.1**
    - For any returned transcript, assert for all consecutive pairs `w_i.end_ms <= w_{i+1}.start_ms`

  - [ ] 12.4 Implement `GET /api/v1/workbench/recordings` and `GET /api/v1/workbench/recordings/{recording_id}` endpoints
    - _Requirements: 4.1, 4.2_

  - [ ] 12.5 Build `/workbench` frontend page
    - MediaRecorder audio capture with Wavesurfer.js waveform preview
    - Submit button calling `POST /api/v1/workbench/analyze`
    - _Requirements: 4.1, 4.5_

  - [ ] 12.6 Build `/workbench/result/[recordingId]` frontend page
    - Wavesurfer.js waveform with per-word score color overlays
    - Overall score display, word-by-word score cards
    - _Requirements: 4.2, 4.3, 4.5_

- [ ] 13. Checkpoint — Ensure AudioWorkbench tests pass

- [ ] 14. IELTS Module
  - [ ] 14.1 Implement IELTSGraph (LangGraph)
    - Nodes: `listen_and_transcribe`, `conduct_test_part` (Parts 1, 2, 3 with structured prompts), `score_turn`, `generate_band_score`, `generate_improvement_plan`
    - Band score computed from weighted average of four dimension scores, rounded to nearest 0.5
    - Improvement plan identifies weakest dimension and assigns targeted exercises
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_

  - [ ]* 14.2 Write property test for IELTS band score range validity
    - **Property 7: IELTS band score range validity**
    - **Validates: Requirements 5.3**
    - Generate random score inputs; assert `band_score_range = [low, high]` where `1.0 <= low <= high <= 9.0` and both are multiples of 0.5

  - [ ]* 14.3 Write property test for improvement plan weakest dimension
    - **Property: Improvement plan targets weakest dimension**
    - **Validates: Requirements 5.4**
    - Generate random four-dimension scores; assert `weakest_dimension` in the plan matches the dimension with the lowest score

  - [ ] 14.4 Implement `GET /api/v1/ielts/sessions/{session_id}/report` endpoint
    - Return `session_reports` row with band score and improvement plan
    - _Requirements: 5.3, 5.4_

  - [ ] 14.5 Build `/ielts` frontend page
    - LiveKit room join, IELTS part progress indicator, audio visualizer
    - _Requirements: 5.1, 9.3_

  - [ ] 14.6 Build `/ielts/report/[sessionId]` frontend page
    - Band score range display, four-dimension score breakdown, improvement plan, daily exercises
    - Show AudioWorkbench recommendation if band score < 5.0
    - _Requirements: 5.3, 5.4, 5.5, 5.6_

- [ ] 15. Speech Profile and Progress
  - [ ] 15.1 Implement `GET /api/v1/profile/speech` endpoint
    - Return current user's `speech_profiles` row
    - _Requirements: 7.1_

  - [ ] 15.2 Implement `GET /api/v1/profile/progress` endpoint
    - Query `session_scores` joined with `sessions` for the user, grouped by week
    - Return `{ fluency: number[], pronunciation: number[], dates: string[] }`
    - _Requirements: 7.4_

  - [ ] 15.3 Implement proficiency level advancement notification
    - Inngest job: after each tutor session, compare proficiency level to previous session
    - If improved across two consecutive sessions, insert row into `notifications` table
    - _Requirements: 7.5_

  - [ ]* 15.4 Write property test for proficiency advancement notification
    - **Property 7.5: Proficiency advancement triggers notification**
    - **Validates: Requirements 7.5**
    - Generate users with two consecutive sessions showing proficiency improvement; assert a notification row exists

  - [ ] 15.5 Build `/progress` frontend page
    - Recharts line charts for fluency and pronunciation trends over time
    - React Flow Speech_Graph showing weak phoneme nodes
    - _Requirements: 7.4_

- [ ] 16. Dashboard and Daily Tasks
  - [ ] 16.1 Implement `GET /api/v1/tasks` and `PATCH /api/v1/tasks/{task_id}/complete` endpoints
    - _Requirements: 2.7, 2.8_

  - [ ] 16.2 Build `/dashboard` frontend page
    - Proficiency badge, today's 3 daily tasks with completion toggle
    - Mini progress chart (Recharts), link to Speech_Graph
    - Supabase Realtime subscription for live task updates
    - _Requirements: 1.4, 7.3, 7.4_

- [ ] 17. Subscriptions and Payments
  - [ ] 17.1 Implement `POST /api/v1/subscriptions/create-order` endpoint
    - Create Razorpay order for the selected plan
    - Return `{ razorpay_order_id, amount, currency }`
    - _Requirements: 10.1_

  - [ ] 17.2 Implement `POST /api/v1/subscriptions/verify` endpoint
    - Verify Razorpay payment signature
    - Update `users.subscription_status = 'active'` and `subscription_expires_at`
    - Update `subscriptions` table
    - _Requirements: 10.2, 10.4_

  - [ ] 17.3 Implement `POST /api/v1/webhooks/razorpay` webhook handler
    - Handle `payment.captured` and `subscription.cancelled` events
    - Update subscription status accordingly
    - _Requirements: 10.4_

  - [ ] 17.4 Implement `GET /api/v1/subscriptions/status` endpoint
    - _Requirements: 10.2_

  - [ ] 17.5 Build `/pricing` frontend page and subscription flow
    - Plan cards, Razorpay checkout integration
    - Show upgrade prompt when subscription is expired
    - _Requirements: 10.1, 10.3_

- [ ] 18. Auth pages and session restore
  - [ ] 18.1 Build `/login` and `/signup` frontend pages using Supabase Auth
    - Email/password and OAuth (Google) sign-in
    - Redirect to `/onboarding` for new users, `/dashboard` for returning users
    - _Requirements: 8.1, 8.2_

  - [ ]* 18.2 Write property test for session data restore on login
    - **Property: User data restored after login**
    - **Validates: Requirements 8.2**
    - Create user, add speech profile data, simulate logout/login, assert profile data is unchanged

  - [ ] 18.3 Implement route protection middleware in Next.js
    - Redirect unauthenticated users to `/login` for all `/dashboard`, `/tutor`, `/chat`, `/workbench`, `/ielts`, `/progress`, `/profile` routes
    - _Requirements: 8.3_

- [ ] 19. Final checkpoint — Ensure all tests pass, ask the user if questions arise

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- Each task references specific requirements for traceability
- Property tests use **Hypothesis** (backend, `@settings(max_examples=100)`) and **fast-check** (frontend)
- Unit tests use **pytest** (backend) and **Vitest + React Testing Library** (frontend)
- Checkpoints at tasks 4, 6, 10, 13, and 19 ensure incremental validation
