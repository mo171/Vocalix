<!-- BEGIN:nextjs-agent-rules -->
# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing any code. Heed deprecation notices.
<!-- END:nextjs-agent-rules -->

## Project Context: What We Are Building

Vocalyx is an AI-powered English fluency and confidence platform focused on spoken communication. The product helps users improve pronunciation, fluency, grammar, and confidence through guided voice practice and personalized learning feedback.

### Core Modules

1. Training Bot: Weekly guided Q and A speaking sessions with post-session feedback.
2. Friendly Bot: Always-available conversational AI for judgment-free practice.
3. Audio Workbench: Record a sentence, get transcription, pronunciation scoring, and sentence-level evaluation.
4. IELTS Adaptive Module: Simulated speaking tests, estimated band range, and targeted daily exercises.

### Product Goal

Enable learners to speak English confidently in interviews, academics, and social settings by delivering measurable speaking improvement through real-time AI interactions.

### Current Frontend Platform

- Next.js 16 with App Router
- React 19
- Tailwind CSS 4 and shadcn/ui component system
- Zustand for client state
- TanStack React Query for server state
- Supabase client integration
- Recharts for analytics visualizations

## Pull Request Summary (Merged)

This summary is based on merged PRs visible in repository history on the main branch.

1. PR #1: landing-page
	- Added and updated landing page foundation and marketing sections.
2. PR #2: auth-pages
	- Implemented authentication pages and related auth flow screens.
3. PR #3: assesment
	- Completed onboarding and assessment experience.
4. PR #4: Dashboard-page
	- Added dashboard page and primary dashboard components.
5. PR #5: tutor-page
	- Implemented tutor landing page and tutor module base UI.
6. PR #6: session
	- Added live session page and session interaction layout.
7. PR #7: tutor-report-page
	- Added tutor report page components and reporting layout.
8. PR #8: workbench
	- Added workbench layout, result components, and audio recording features.

## Agent

Treat this section as the project's Claude.md-style operating context for new chat sessions.

### Mission

Build and refine the Vocalyx frontend as an AI-first spoken-English learning product that improves fluency, pronunciation, and confidence.

### Primary Focus Order

1. Keep user-facing flows working end to end: landing, auth, onboarding, dashboard, tutor, session, workbench, report.
2. Prioritize production-safe changes over cosmetic refactors.
3. Preserve existing UI patterns and component conventions unless explicitly asked to redesign.
4. Keep changes small, testable, and aligned with current folder structure.

### Working Rules For New Sessions

1. Read this file before making changes.
2. Respect Next.js 16 breaking changes and check docs in node_modules/next/dist/docs when behavior is uncertain.
3. Prefer editing existing components over creating duplicate variants.
4. Maintain route-group structure in src/app:
	- (auth)
	- (protectedroutes)
5. Reuse UI primitives in src/components/ui before adding new base components.
6. Keep state local when possible; use Zustand and React Query only when shared or async state is needed.
7. Avoid introducing heavy new dependencies unless required by the feature request.

### Product Context To Keep In Mind

1. Training Bot is for weekly guided speaking analysis and task generation.
2. Friendly Bot is for always-on, low-pressure conversation practice.
3. Audio Workbench is for recording, transcript review, and pronunciation scoring.
4. IELTS module should map practice to speaking evaluation criteria.

### Pull Request Context

Use the merged PR summary above as the baseline capability map. When adding new work:

1. Reference which existing PR area is being extended.
2. Note regressions that may impact earlier flows (for example, dashboard cards, session controls, or workbench recording).
3. Keep new changes backward-compatible with existing pages unless a breaking change is intentional.

### Definition Of Good Output

1. Clear UX in both desktop and mobile views.
2. No broken route transitions.
3. Components remain readable and reusable.
4. Copy stays aligned with confidence-building language.
5. Changes are documented briefly in relevant README or PR notes when scope is significant.