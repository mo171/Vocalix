# Vocalyx

![Vocalyx Landing Preview](frontend/public/image1.png)

AI-powered English fluency and confidence platform focused on helping learners speak naturally, clearly, and without fear of judgment.

## What We Are Building

Vocalyx is designed for users who struggle with spoken English fluency, pronunciation, and confidence, especially due to Mother Tongue Influence (MTI). The platform provides a safe, always-available space to practice spoken English with AI.

Core product goals:

1. Improve pronunciation and fluency through live voice interaction.
2. Build confidence with judgment-free conversational practice.
3. Deliver measurable progress with personalized feedback and daily tasks.

## Product Modules

1. Training Bot (weekly guided speaking session)
2. Friendly Bot (always-available conversational practice)
3. Audio Workbench (record, transcribe, and score pronunciation)
4. IELTS Adaptive Module (simulated speaking tests and targeted plans)

## User Journey (High-Level)

1. User reads/speaks a prompt.
2. System transcribes and analyzes fluency, pronunciation, grammar, and vocabulary.
3. User level and weak patterns are identified.
4. Dashboard shows progress insights.
5. Personalized improvement tasks are generated.

## Tech Stack

### Frontend (Current Workspace)

- Next.js 16 (App Router)
- React 19
- Tailwind CSS 4
- shadcn/ui + Radix primitives
- Zustand (state management)
- TanStack React Query (server state/data fetching)
- Supabase JS client (auth/data integration)
- Recharts (analytics visualizations)

### Frontend (Planned/PRD)

- Vercel AI SDK (streaming AI UI)
- LiveKit + WebRTC (real-time audio sessions)
- MediaRecorder + Web Audio API (capture/control)
- Wavesurfer.js (waveform/audio UI)
- React Flow (speech/learning flow visualization)

### Backend and AI (PRD)

- FastAPI (async API orchestration)
- LangGraph + LangChain (agent workflows and tools)
- OpenAI / Claude APIs (reasoning and conversation)
- Whisper / Deepgram (speech-to-text)
- MFA + custom HF models (phoneme alignment and pronunciation scoring)
- Supabase Postgres + pgvector (storage and embeddings)
- Inngest (async jobs/workflows)
- ElevenLabs (text-to-speech)

## Frontend Structure Snapshot

Current frontend already includes:

1. Marketing landing page sections (hero, features, testimonials, pricing, CTA)
2. Auth route group (login and signup)
3. Protected route group (dashboard, onboarding, tutor, workbench)
4. Reusable UI system under shadcn-style components
5. Domain components for dashboard, onboarding, reports, sessions, and tutor flows

## Project Layout

```text
Vocalix/
	backend/
	frontend/        # Next.js app (UI + routes + components)
	PRD.MD           # Product requirements and architecture
	readme.md        # Project overview (this file)
```

## Local Development

From the frontend folder:

```bash
npm install
npm run dev
```

Then open http://localhost:3000.
