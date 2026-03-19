# Voclayx: AI-Powered English Fluency and Confidence Platform

---

## Problem Statement

In India, people have difficulty speaking English in terms of fluency and pronunciation due to Mother Tongue Influence (MTI). Because of this, they may refrain from applying for interviews and may experience weaker social interactions.

---

## Solution

- *Real-time, low-latency, bi-directional voice conversation with an AI agent*

Voclayx provides a judgment-free environment where users can interact with specialized AI agents to improve speaking skills and build confidence.

---

## Key Features

### Training Bot

Once per week, users engage in a conversational Q&A session where the AI asks human-like questions. The system analyzes:

- Accent and pronunciation  
- Word usage  
- Sentence phrasing  

After the session, users receive:

- Weekly improvement phrases  
- Vocabulary suggestions  
- Daily task recommendations (3 tasks)  

**Task categories include:**

- Pronunciation practice  
- Confidence building  
- General speaking tips  

---

### Friendly Bot

An always-available conversational AI companion for natural, judgment-free English practice.

---

### AudioWorkbench

Users record a sentence and receive:

- Time-aligned transcription  
- Word-level pronunciation scoring  
- Overall sentence evaluation  

---

### IELTS Preparation Module (Adaptive)

- Simulated speaking tests based on IELTS format  
- AI-driven evaluation across fluency, pronunciation, grammar, and vocabulary  
- Estimated band score range (non-official)  
- Personalized improvement plan based on weak areas  
- Targeted daily exercises aligned with IELTS scoring criteria  

---

## System Flow

1. User reads a test paragraph  
2. System analyzes input  
3. Determines proficiency level  
4. Categorizes (Beginner, Novice, Professional)  
5. Dashboard displays insights and progress  

---

## Architectural Breakdown

### Frontend Tech Stack

| Category | Tech | Usage |
|----------|------|------|
| Core | Next.js | App framework / Routing |
| Core | TypeScript | Type safety |
| UI | Tailwind CSS | Styling |
| UI | shadcn/ui | UI components |
| AI / Streaming | Vercel AI SDK | AI streaming UI |
| Real-Time Voice | LiveKit | Voice infrastructure (WebRTC) |
| Real-Time Voice | WebRTC | Real-time audio |
| Real-Time Voice | MediaRecorder API | Audio capture |
| Real-Time Voice | Web Audio API | Audio control |
| Voice Output | ElevenLabs | AI voice (TTS) |
| State & Data | Zustand | State management |
| State & Data | React Query (TanStack) | Data fetching |
| Realtime Sync | Supabase Realtime | Live updates |
| Visualization | React Flow | Speech graph |
| Visualization | Recharts | Analytics charts |
| Audio UI | Wavesurfer.js | Waveform UI |
| Engagement Layer | Stream (GetStream) | Chat + feeds |
| Auth | Supabase Auth | Authentication |

---

### Backend Tech Stack

| Category | Tech | Usage |
|----------|------|------|
| Core Backend | FastAPI | API orchestration / Async backend |
| Auth & Billing | Clerk | Auth + User management |
| Auth & Billing | Razorpay | Subscriptions / Payments |
| Real-Time Layer | LiveKit | Voice sessions + Signaling + Events |
| AI Orchestration | LangGraph | Agent workflows |
| AI Orchestration | LangChain | Tool calling / Integrations |
| LLM Layer | OpenAI / Claude APIs | Reasoning + Conversation |
| Speech Processing | Whisper (HF/OpenAI) | Speech-to-text |
| Speech Processing | Deepgram (optional) | Low-latency ASR |
| Phoneme & Pronunciation | Montreal Forced Aligner (MFA) | Phoneme alignment |
| Phoneme & Pronunciation | Custom HF models | Pronunciation scoring |
| Voice Output | ElevenLabs | Text-to-speech |
| Personalization Engine | Custom Speech Profile Service | User speech modeling |
| Database | Supabase (Postgres) | Primary DB |
| Database | pgvector | Embeddings / Vector search |
| Async & Workflows | Inngest | Background jobs / Pipelines |
| Realtime Sync | Supabase Realtime | Live updates |
| Tooling Layer | Custom Tools (via LangChain) | Analysis + Task generation |
| Analytics Engine | Custom scoring services | Fluency / Pronunciation metrics |
| Queue / Processing | Redis (optional) | Caching + Queues |
| Integrations | LMS APIs | College systems |
| Integrations | Hiring APIs | Interview platforms |

---

### AI / ML Models Stack

| Category | Model / Tech | Usage |
|----------|-------------|------|
| Speech-to-Text (ASR) | Whisper Large v3 | High accuracy transcription |
| Speech-to-Text (ASR) | Deepgram Nova / Enhanced | Low-latency streaming ASR |
| Phoneme Alignment | Montreal Forced Aligner (MFA) | Word → phoneme mapping |
| Phoneme Alignment | Wav2Vec2 Phoneme (HF) | Phoneme prediction |
| Pronunciation Scoring | Wav2Vec2 (fine-tuned) | Pronunciation scoring |
| Pronunciation Scoring | HuBERT (fine-tuned) | Speech representation learning |
| MTI Detection Model | LightGBM / Neural Net | Accent pattern detection |
| LLM Layer | GPT-4 / Claude 3 | Reasoning + feedback generation |
| Small Real-Time Models | PyTorch lightweight / DSP | Fillers, pauses, speech rate |
| Text-to-Speech | ElevenLabs | Natural voice generation |
| Embeddings | text-embedding-3-large | Similarity tracking |
| Embeddings | Instructor-XL (HF) | Pattern clustering |
| Learning Loop | Custom fine-tuning pipeline | Model improvement from user data |

---

### Tech Stack Summary

| Layer | Description |
|-------|------------|
| Frontend | Next.js application (UI + user interaction) |
| Real-Time Layer | LiveKit for audio streaming |
| Backend | FastAPI handling APIs and logic |
| AI Agents | LangGraph-based decision system |
| Speech Processing | ASR + phoneme analysis |
| Scoring Engine | Pronunciation + fluency evaluation |
| Personalization Engine | User learning profile |
| Database | Supabase storage |
| Async Layer | Inngest background processing |
| Voice Output | ElevenLabs speech synthesis |

---

## System Design Flow

```
User Input (LiveKit Audio Stream)
        ↓
Backend (Audio Chunks)
        ↓
ASR (Whisper / Deepgram)
        ↓
Alignment (Word + Phoneme)
        ↓
AI Evaluation (Pronunciation, Fluency, Grammar)
        ↓
Scoring (Multi-metric)
        ↓
Storage (Audio + Errors)
        ↓
User Profile (Weak Patterns)
        ↓
Feedback (Tasks)

        ↺ Learning Loop back to AI Evaluation
```

---

## Future Enhancements

- Real-time pronunciation correction  
- Multi-language support  
- Personalized AI tutor adaptation  