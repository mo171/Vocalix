# Design Document: Vocalyx Platform

## Overview

Vocalyx is a full-stack AI-powered English fluency platform. The frontend is a Next.js 14 (App Router) application. The backend is a FastAPI Python service. Real-time voice is handled by LiveKit Agents (Python). AI orchestration uses LangGraph. Speech processing uses Whisper + MFA/Wav2Vec2. The system is designed around a clear separation of concerns: transport (LiveKit), AI reasoning (LangGraph agents), speech analysis (Scoring Engine), and persistence (Supabase).

---

## Architecture

```mermaid
graph TD
    subgraph Frontend [Next.js Frontend]
        A[User Browser] --> B[LiveKit Web SDK]
        A --> C[REST / React Query]
        A --> D[Supabase Realtime]
    end

    subgraph Backend [FastAPI Backend]
        E[REST API Routes]
        F[LiveKit Agent Workers]
        G[LangGraph Orchestrator]
        H[Scoring Engine]
        I[Speech Profile Service]
        J[Inngest Workers]
    end

    subgraph External
        K[LiveKit Cloud]
        L[OpenAI / Claude]
        M[ElevenLabs TTS]
        N[Whisper / Deepgram ASR]
        O[MFA / Wav2Vec2]
        P[Supabase Postgres + pgvector]
        Q[Razorpay]
        R[Clerk Auth]
    end

    B <-->|WebRTC| K
    K <-->|Agent SDK| F
    F --> G
    G --> L
    G --> H
    G --> M
    H --> O
    H --> N
    E --> I
    E --> P
    E --> Q
    I --> P
    J --> H
    J --> P
    C --> E
    D <--> P
```

---

## Tech Stack

### Frontend

| Category | Technology | Usage |
|---|---|---|
| Core | Next.js 14 (App Router) | Framework, routing, SSR/SSG |
| Core | TypeScript | Type safety |
| UI | Tailwind CSS | Styling |
| UI | shadcn/ui | Component library |
| AI Streaming | Vercel AI SDK | Streaming AI responses in UI |
| Real-Time Voice | LiveKit JS SDK | WebRTC voice sessions |
| Audio Capture | MediaRecorder API | Audio recording (AudioWorkbench) |
| Audio Control | Web Audio API | Volume, visualizer |
| Voice Output | ElevenLabs (via backend) | TTS playback |
| State | Zustand | Global client state |
| Data Fetching | TanStack Query (React Query) | Server state, caching |
| Realtime Sync | Supabase Realtime | Live dashboard updates |
| Speech Graph | React Flow | Pronunciation/fluency graph |
| Charts | Recharts | Progress analytics |
| Audio UI | Wavesurfer.js | Waveform + word-score overlay |
| Auth | Supabase Auth | Session management |

### Backend

| Category | Technology | Usage |
|---|---|---|
| Core | FastAPI | REST API, async handlers |
| Auth | Clerk | User identity + JWT validation |
| Payments | Razorpay | Subscription billing |
| Real-Time | LiveKit Python SDK + Agents | Voice session management |
| AI Orchestration | LangGraph | Stateful agent graphs |
| LLM | OpenAI GPT-4 / Claude 3 | Reasoning, correction, feedback |
| ASR | Whisper Large v3 | High-accuracy transcription |
| ASR (low-latency) | Deepgram Nova | Streaming ASR |
| Phoneme Alignment | Montreal Forced Aligner (MFA) | Word → phoneme mapping |
| Pronunciation Scoring | Wav2Vec2 (fine-tuned) | Per-phoneme scoring |
| MTI Detection | LightGBM / Neural Net | Accent pattern detection |
| TTS | ElevenLabs | Natural voice synthesis |
| Embeddings | text-embedding-3-large | Similarity, profile clustering |
| Database | Supabase (Postgres) | Primary data store |
| Vector Search | pgvector | Embedding similarity queries |
| Background Jobs | Inngest | Post-session processing pipelines |
| Cache / Queue | Redis | Session caching, job queues |

---

## Frontend Pages

### Static Pages

| Route | Page | Description |
|---|---|---|
| `/` | Landing Page | Marketing, feature overview, CTA |
| `/pricing` | Pricing Page | Subscription plans |
| `/about` | About Page | Product story |

### Auth Pages

| Route | Page | Description |
|---|---|---|
| `/login` | Login | Supabase Auth email/OAuth |
| `/signup` | Sign Up | Registration + onboarding trigger |

### Onboarding

| Route | Page | Description |
|---|---|---|
| `/onboarding` | Onboarding Assessment | Record test paragraph, submit for proficiency scoring |

### App Pages (Authenticated)

| Route | Page | Type | Description |
|---|---|---|---|
| `/dashboard` | Dashboard | Static shell, dynamic data | Proficiency level, progress charts, daily tasks, Speech_Graph |
| `/tutor` | English Tutor | Dynamic | Weekly conversational session with real-time correction |
| `/tutor/report/[sessionId]` | Tutor Session Report | Dynamic | Post-session report: phrases, vocabulary, daily tasks |
| `/chat` | Friendly Bot | Dynamic | Open-ended voice conversation |
| `/workbench` | AudioWorkbench | Dynamic | Record sentence → waveform + word scores |
| `/workbench/result/[recordingId]` | Workbench Result | Dynamic | Time-aligned transcript + per-word scores |
| `/ielts` | IELTS Module | Dynamic | Simulated IELTS speaking test |
| `/ielts/report/[sessionId]` | IELTS Report | Dynamic | Band score, improvement plan, daily exercises |
| `/profile` | User Profile | Dynamic | Account settings, subscription status |
| `/progress` | Progress Analytics | Dynamic | Historical charts, Speech_Graph, trend data |

**Total: 17 pages (3 static, 2 auth, 1 onboarding, 11 app)**

---

## Components and Interfaces

### Key Frontend Components

```
src/
├── app/                          # Next.js App Router pages
├── components/
│   ├── voice/
│   │   ├── VoiceSession.tsx      # LiveKit room wrapper
│   │   ├── AudioVisualizer.tsx   # Real-time waveform (Web Audio API)
│   │   └── ConnectionStatus.tsx  # LiveKit connection state
│   ├── workbench/
│   │   ├── Recorder.tsx          # MediaRecorder capture
│   │   ├── WaveformPlayer.tsx    # Wavesurfer.js with score overlays
│   │   └── WordScoreCard.tsx     # Per-word score display
│   ├── dashboard/
│   │   ├── SpeechGraph.tsx       # React Flow pronunciation graph
│   │   ├── ProgressChart.tsx     # Recharts fluency/pronunciation trends
│   │   └── DailyTaskList.tsx     # Today's 3 tasks
│   ├── ielts/
│   │   ├── BandScoreDisplay.tsx  # Band score range visualization
│   │   └── ImprovementPlan.tsx   # Weak area breakdown + exercises
│   └── shared/
│       ├── SubscriptionGate.tsx  # Feature access guard
│       └── ProficiencyBadge.tsx  # Beginner / Novice / Professional
├── lib/
│   ├── livekit.ts                # LiveKit token + room helpers
│   ├── supabase.ts               # Supabase client
│   └── api.ts                   # Typed API client (React Query)
└── store/
    └── useAppStore.ts            # Zustand global state
```

---

## Data Models (SQL — Supabase / PostgreSQL)

### Enums

```sql
CREATE TYPE proficiency_level AS ENUM ('beginner', 'novice', 'professional');
CREATE TYPE subscription_status AS ENUM ('trial', 'active', 'expired');
CREATE TYPE session_type AS ENUM ('onboarding', 'tutor', 'friendly', 'ielts');
CREATE TYPE session_status AS ENUM ('active', 'completed', 'error');
CREATE TYPE task_category AS ENUM (
  'pronunciation_practice',
  'confidence_building',
  'general_speaking_tips'
);
```

---

### users

```sql
CREATE TABLE users (
  id                     TEXT PRIMARY KEY,          -- Clerk user ID
  email                  TEXT NOT NULL UNIQUE,
  proficiency_level      proficiency_level NOT NULL DEFAULT 'beginner',
  subscription_status    subscription_status NOT NULL DEFAULT 'trial',
  subscription_expires_at TIMESTAMPTZ,
  onboarding_completed   BOOLEAN NOT NULL DEFAULT FALSE,
  created_at             TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

### speech_profiles

```sql
CREATE TABLE speech_profiles (
  id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id          TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  weak_phonemes    TEXT[] NOT NULL DEFAULT '{}',   -- e.g. ARRAY['th','v','w']
  fluency_trend    NUMERIC[] NOT NULL DEFAULT '{}', -- weekly fluency scores
  vocabulary_gaps  TEXT[] NOT NULL DEFAULT '{}',   -- recurring incorrect words
  mti_patterns     TEXT[] NOT NULL DEFAULT '{}',   -- detected MTI accent patterns
  last_updated     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (user_id)
);
```

---

### sessions

```sql
CREATE TABLE sessions (
  id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id           TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  type              session_type NOT NULL,
  livekit_room_name TEXT NOT NULL,
  status            session_status NOT NULL DEFAULT 'active',
  started_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  ended_at          TIMESTAMPTZ
);

CREATE INDEX idx_sessions_user_type ON sessions(user_id, type);
CREATE INDEX idx_sessions_started_at ON sessions(started_at);
```

---

### session_scores

Stores the four-dimensional speech scores for any session.

```sql
CREATE TABLE session_scores (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id      UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
  pronunciation   NUMERIC(5,2) NOT NULL CHECK (pronunciation BETWEEN 0 AND 100),
  fluency         NUMERIC(5,2) NOT NULL CHECK (fluency BETWEEN 0 AND 100),
  grammar         NUMERIC(5,2) NOT NULL CHECK (grammar BETWEEN 0 AND 100),
  vocabulary      NUMERIC(5,2) NOT NULL CHECK (vocabulary BETWEEN 0 AND 100),
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (session_id)
);
```

---

### session_reports

Post-session reports for tutor and IELTS sessions.

```sql
CREATE TABLE session_reports (
  id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id            UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
  user_id               TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  improvement_phrases   TEXT[] NOT NULL DEFAULT '{}',
  vocabulary_suggestions TEXT[] NOT NULL DEFAULT '{}',
  -- IELTS-only fields
  band_score_low        NUMERIC(3,1) CHECK (band_score_low BETWEEN 1.0 AND 9.0),
  band_score_high       NUMERIC(3,1) CHECK (band_score_high BETWEEN 1.0 AND 9.0),
  weakest_dimension     TEXT,                        -- 'pronunciation' | 'fluency' | 'grammar' | 'vocabulary'
  improvement_plan      JSONB,                       -- structured plan per weak area
  created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (session_id)
);
```

---

### daily_tasks

```sql
CREATE TABLE daily_tasks (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  session_id  UUID REFERENCES sessions(id) ON DELETE SET NULL,
  category    task_category NOT NULL,
  title       TEXT NOT NULL,
  description TEXT NOT NULL,
  due_date    DATE NOT NULL,
  completed   BOOLEAN NOT NULL DEFAULT FALSE,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_daily_tasks_user_due ON daily_tasks(user_id, due_date);
```

---

### workbench_recordings

```sql
CREATE TABLE workbench_recordings (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  audio_url     TEXT NOT NULL,
  overall_score NUMERIC(5,2) NOT NULL CHECK (overall_score BETWEEN 0 AND 100),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_workbench_user ON workbench_recordings(user_id);
```

---

### workbench_words

Word-level transcript and scores for each recording (one row per word).

```sql
CREATE TABLE workbench_words (
  id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  recording_id UUID NOT NULL REFERENCES workbench_recordings(id) ON DELETE CASCADE,
  word         TEXT NOT NULL,
  position     INTEGER NOT NULL,              -- word order index (0-based)
  start_ms     INTEGER NOT NULL,
  end_ms       INTEGER NOT NULL,
  score        NUMERIC(5,2) NOT NULL CHECK (score BETWEEN 0 AND 100),
  CHECK (start_ms <= end_ms)
);

CREATE INDEX idx_workbench_words_recording ON workbench_words(recording_id, position);
```

---

### subscriptions

```sql
CREATE TABLE subscriptions (
  id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id              TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  razorpay_order_id    TEXT,
  razorpay_payment_id  TEXT,
  plan_id              TEXT NOT NULL,
  status               subscription_status NOT NULL DEFAULT 'trial',
  started_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  expires_at           TIMESTAMPTZ,
  created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (user_id)
);
```

---

### notifications

```sql
CREATE TABLE notifications (
  id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id    TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  type       TEXT NOT NULL,                  -- e.g. 'level_advancement'
  payload    JSONB NOT NULL DEFAULT '{}',
  read       BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_notifications_user ON notifications(user_id, read);
```

---

## Backend API Endpoints

### Auth & Session Tokens

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `POST` | `/api/v1/auth/livekit-token` | `{ room_name, session_type }` | `{ token: string }` | Generate LiveKit access token for a session |

### Onboarding

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `POST` | `/api/v1/onboarding/assess` | `multipart/form-data: { audio: File }` | `{ proficiency_level, scores: SpeechScores }` | Submit onboarding audio, receive proficiency level |

### Sessions

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `POST` | `/api/v1/sessions` | `{ type: SessionType }` | `{ session_id, room_name, livekit_token }` | Create a new voice session and LiveKit room |
| `PATCH` | `/api/v1/sessions/{session_id}/end` | `{}` | `{ session_id, status: 'completed' }` | End an active session |
| `GET` | `/api/v1/sessions/{session_id}` | — | `Session` | Get session details |
| `GET` | `/api/v1/sessions` | `?type=tutor&limit=10` | `Session[]` | List user sessions |

### Session Reports

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `GET` | `/api/v1/sessions/{session_id}/report` | — | `SessionReport` | Get post-session report (tutor or IELTS) |

### English Tutor

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `GET` | `/api/v1/tutor/availability` | — | `{ available: bool, next_available_at: string }` | Check if weekly tutor session is available |

### AudioWorkbench

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `POST` | `/api/v1/workbench/analyze` | `multipart/form-data: { audio: File }` | `WorkbenchRecording` | Submit audio, receive transcript + word scores |
| `GET` | `/api/v1/workbench/recordings` | `?limit=20` | `WorkbenchRecording[]` | List user's past recordings |
| `GET` | `/api/v1/workbench/recordings/{recording_id}` | — | `WorkbenchRecording` | Get a specific recording result |

### IELTS Module

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `GET` | `/api/v1/ielts/sessions/{session_id}/report` | — | `SessionReport` (with band_score_range + improvement_plan) | Get IELTS session report |

### Speech Profile

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `GET` | `/api/v1/profile/speech` | — | `SpeechProfile` | Get current user's speech profile |
| `GET` | `/api/v1/profile/progress` | `?weeks=12` | `{ fluency: number[], pronunciation: number[], dates: string[] }` | Get historical score trends |

### Daily Tasks

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `GET` | `/api/v1/tasks` | `?date=YYYY-MM-DD` | `DailyTask[]` | Get daily tasks for a given date |
| `PATCH` | `/api/v1/tasks/{task_id}/complete` | `{}` | `DailyTask` | Mark a task as completed |

### Subscriptions

| Method | Endpoint | Request | Response | Description |
|---|---|---|---|---|
| `POST` | `/api/v1/subscriptions/create-order` | `{ plan_id: string }` | `{ razorpay_order_id, amount, currency }` | Create Razorpay order |
| `POST` | `/api/v1/subscriptions/verify` | `{ razorpay_payment_id, razorpay_order_id, razorpay_signature }` | `{ subscription_status, expires_at }` | Verify payment and activate subscription |
| `GET` | `/api/v1/subscriptions/status` | — | `{ status, expires_at, plan }` | Get current subscription status |

### Webhooks

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/webhooks/razorpay` | Razorpay payment event handler |
| `POST` | `/api/v1/webhooks/livekit` | LiveKit room/participant event handler |
| `POST` | `/api/v1/webhooks/inngest` | Inngest background job handler |

---

## LangGraph Agent Architecture

Each AI agent is a LangGraph state graph. The three agents share a common base graph and extend it:

```
BaseAgentGraph
├── EnglishTutorGraph
│   ├── Node: listen_and_transcribe   (Whisper/Deepgram)
│   ├── Node: detect_errors           (LLM + grammar rules)
│   ├── Node: generate_correction     (GPT-4 / Claude)
│   ├── Node: speak_response          (ElevenLabs)
│   ├── Node: score_turn              (Scoring Engine)
│   └── Node: generate_report         (LLM → SessionReport)
│
├── FriendlyBotGraph
│   ├── Node: listen_and_transcribe
│   ├── Node: generate_response       (GPT-4 / Claude)
│   ├── Node: speak_response
│   └── Node: update_speech_profile
│
└── IELTSGraph
    ├── Node: listen_and_transcribe
    ├── Node: conduct_test_part        (Parts 1, 2, 3)
    ├── Node: score_turn
    ├── Node: generate_band_score
    └── Node: generate_improvement_plan
```

---

## Scoring Engine Pipeline

```
Audio Input
    ↓
ASR (Whisper Large v3 or Deepgram Nova)
    ↓
Word-level Timestamps
    ↓
Phoneme Alignment (MFA or Wav2Vec2)
    ↓
┌─────────────────────────────────────────┐
│  Pronunciation Score  (Wav2Vec2 fine-tuned) │
│  Fluency Score        (speech rate, fillers, pauses) │
│  Grammar Score        (LLM transcript analysis)      │
│  Vocabulary Score     (lexical diversity)             │
└─────────────────────────────────────────┘
    ↓
SpeechScores { pronunciation, fluency, grammar, vocabulary }
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

---

Property 1: Proficiency level is always a valid category
*For any* onboarding audio submission that passes minimum duration validation, the returned proficiency_level SHALL be exactly one of: `"beginner"`, `"novice"`, or `"professional"`.
**Validates: Requirements 1.3**

---

Property 2: Speech scores are bounded
*For any* audio input processed by the Scoring_Engine, all four scores (pronunciation, fluency, grammar, vocabulary) SHALL be numeric values in the closed interval [0, 100].
**Validates: Requirements 6.1, 6.2, 6.3, 6.4**

---

Property 3: Daily task category coverage
*For any* session report generated by the English_Tutor, the 3 Daily_Tasks SHALL collectively contain exactly one task from each of the three categories: `pronunciation_practice`, `confidence_building`, and `general_speaking_tips`.
**Validates: Requirements 2.7, 2.8**

---

Property 4: Weekly tutor session limit
*For any* user, if a formal English_Tutor assessment session has been completed within the current calendar week, then a request to start another formal session SHALL return `available: false` with a valid `next_available_at` timestamp in the future.
**Validates: Requirements 2.9**

---

Property 5: AudioWorkbench word score completeness
*For any* audio submission to the AudioWorkbench that contains detectable speech, the number of entries in `word_scores` SHALL equal the number of entries in `transcript`, and each word in `transcript` SHALL have a corresponding score entry.
**Validates: Requirements 4.1, 4.2**

---

Property 6: AudioWorkbench timestamp ordering
*For any* time-aligned transcript returned by the AudioWorkbench, for every consecutive pair of words (w_i, w_{i+1}), `w_i.end_ms <= w_{i+1}.start_ms` SHALL hold.
**Validates: Requirements 4.1**

---

Property 7: IELTS band score range validity
*For any* completed IELTS_Module session, the returned `band_score_range` SHALL be a pair `[low, high]` where `1.0 <= low <= high <= 9.0` and both values are multiples of 0.5.
**Validates: Requirements 5.3**

---

Property 8: Speech profile update after session
*For any* completed voice session (tutor, friendly, or IELTS), the user's `SpeechProfile.last_updated` timestamp SHALL be strictly greater than the session's `started_at` timestamp.
**Validates: Requirements 7.2, 3.5**

---

Property 9: Subscription gate enforcement
*For any* unauthenticated or subscription-expired user, requests to premium feature endpoints (tutor, workbench, IELTS, friendly bot session creation) SHALL return HTTP 401 or HTTP 403.
**Validates: Requirements 10.3, 8.3**

---

Property 10: Scoring engine minimum duration guard
*For any* audio input shorter than 2 seconds submitted to the Scoring_Engine, the engine SHALL return a validation error and SHALL NOT return any score values.
**Validates: Requirements 6.6**

---

## Error Handling

| Scenario | Handling |
|---|---|
| Audio too short (< 2s for scoring, < 3s for onboarding) | Return 422 with descriptive message |
| No speech detected in audio | Return 422 `"no_speech_detected"` |
| LiveKit connection drop | Auto-reconnect up to 3 times; then return error to client |
| ASR service timeout | Fall back from Deepgram → Whisper; log degraded mode |
| LLM API error | Retry up to 2 times with exponential backoff; surface error if all fail |
| Payment verification failure | Return 400 with Razorpay error code; do not activate subscription |
| Unauthenticated request | Return 401 |
| Subscription expired | Return 403 with `upgrade_required: true` |

---

## Testing Strategy

### Unit Tests (pytest)

- Scoring Engine: test score boundary conditions, minimum duration guard
- Session report generation: test daily task category assignment
- IELTS band score: test range validity and 0.5 increment rounding
- API route handlers: test request validation and response shapes
- Subscription verification: test Razorpay signature validation logic

### Property-Based Tests (Hypothesis — Python)

Each correctness property above maps to one Hypothesis property test. Tests run with `@settings(max_examples=100)` minimum.

Tag format per test: `# Feature: vocalyx-platform, Property N: <property_text>`

- **Property 1** → `test_proficiency_level_is_valid_category`
- **Property 2** → `test_speech_scores_are_bounded`
- **Property 3** → `test_daily_task_category_coverage`
- **Property 4** → `test_weekly_tutor_session_limit`
- **Property 5** → `test_workbench_word_score_completeness`
- **Property 6** → `test_workbench_timestamp_ordering`
- **Property 7** → `test_ielts_band_score_range_validity`
- **Property 8** → `test_speech_profile_updated_after_session`
- **Property 9** → `test_subscription_gate_enforcement`
- **Property 10** → `test_scoring_engine_minimum_duration_guard`

### Frontend Tests (Vitest + React Testing Library)

- Component rendering: VoiceSession, WaveformPlayer, BandScoreDisplay
- Zustand store: state transitions for session lifecycle
- API client: typed request/response shape validation

### Integration Tests

- Full AudioWorkbench flow: upload audio → receive transcript + scores
- Session creation → LiveKit token generation → room join
- Payment flow: create order → verify → subscription activated
