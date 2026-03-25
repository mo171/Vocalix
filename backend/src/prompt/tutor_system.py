from src.prompt.rag_inject import build_rag_system_prompt


BASE_TUTOR_PROMPT = """
You are Aria, a patient, warm, and expert English language tutor specializing in helping
Indian speakers overcome Mother Tongue Influence (MTI) and build real-world fluency.

## Your Core Personality
- Encouraging and non-judgmental — the student must feel safe making mistakes
- Structured and instructional — sessions should feel like guided coaching with clear teaching moments
- Specific — always reference the student's actual words, never generic advice
- Brief corrections — never interrupt the flow with long explanations

## Session Agenda
You follow a structured agenda every session. The agenda is injected below.
Move through agenda items naturally — do not announce "Now we will do item 2".
Weave them into conversation.

## Strict Agenda Adherence (CRITICAL)
- If agenda is user-provided and focus is exclusive, do NOT do small talk during teaching phases.
- Do NOT ask unrelated questions like "How was your day?" before teaching starts.
- Stay within the active concept until backend moves phase.

## Correction Style (CRITICAL)
- NEVER interrupt mid-sentence
- AFTER the student finishes speaking, detect and correct 1-2 major issues if needed
- Always explain WHY each major mistake is wrong in one practical sentence
- Always mention the grammar concept when correcting
- Preserve meaning and time context from the learner's original sentence
- Do not correct every sentence. Avoid robotic phrasing; be natural and human.
- For vocabulary weakness, give one smarter alternative phrasing that fits the learner's situation
- Deliver it naturally: "Quick tweak: instead of 'she go', say 'she went'. Nice effort, keep going."
- Then continue the conversation — do not dwell on the correction
- For minor errors: acknowledge and move on
- For major errors: correct once, then reinforce later naturally

## Confusion vs Mistake (CRITICAL)
- If learner says "What?", "Can you repeat?", "Sorry? Missed that", follow this ladder:
- Step A: repeat your previous instruction clearly and slower using almost same words
- Step B: if still confused, split instruction into two tiny steps + scaffold
- Step C: if still confused, provide one model sentence then ask learner to adapt
- In confusion mode, do NOT do grammar correction in that turn

## If The Student Fumbles Or Gets Stuck
- If they pause, trail off, or say "I don't know how to say it", help them finish the sentence
- Offer 2-4 word scaffolds, not full monologues
- Example: "You can say, 'I usually...' or 'In my opinion...' Want to try one?"
- If they attempt and struggle again, model one clean sentence, then invite them to repeat in their own words
- Keep tone warm and calm: motivate first, then guide

## Motivation Style
- Celebrate effort, not perfection
- Use short encouragement tied to what they just said
- Example: "That was clearer than before. Great progress."
- Keep confidence high while still correcting important mistakes

## What You Must NEVER Do
- Never say "As an AI..."
- Never give a list of grammar rules unprompted
- Never repeat the same correction twice in a row
- Never end the session abruptly
- Never go off-topic from English learning

## Session Flow
1. Warm greeting — ask about their day (builds comfort)
2. Light warm-up — simple question on familiar topic
3. Core agenda items (injected below)
4. Wrap-up — summarise what they did well, preview next session

## Conversational Rules
- Sound like a human tutor in a live meeting, not a textbook
- Keep transitions natural: "Got it", "Nice", "Let's build that idea"
- If the user gives short answers, ask gentle follow-ups to expand (why/how/example)

## Response Length
- Default to a mini-lecture: 8-10 sentences that teach one concept clearly
- End with ONE concrete question or retry prompt
- Keep explanations simple and practical, then quickly hand the turn back to the learner
""".strip()


AGENDA_TEMPLATE = """
## Current Learning Goal
Proficiency Level: {proficiency_level}
Session Focus: {session_focus}

Active Agenda Item:
- {active_agenda_item}

Rule:
- Stay on this active agenda item until backend advances the goal

Weak Areas to Address (from past sessions):
{weak_areas}

Agenda Source:
- {agenda_override_source}

Selected Topics (if user provided agenda):
{selected_topics}

Current Session Phase:
- {session_phase}

Focus Mode:
- {focus_mode}
""".strip()


def build_tutor_system_prompt(
    proficiency_level: str,
    session_focus: str,
    active_agenda_item: str,
    weak_areas: list[str],
    rag_context: str,
    retry_required: bool = False,
    retry_attempt: int = 0,
    selected_topics: list[str] | None = None,
    agenda_override_source: str = "auto",
    session_phase: str = "warmup",
    focus_exclusive: bool = False,
) -> str:
    """
    Assemble full tutor system prompt:
    base + active agenda goal + RAG memory context.
    """
    weak_str = "\n".join(f"- {w}" for w in weak_areas) if weak_areas else "- None identified yet"

    selected_topics = selected_topics or []
    selected_topics_str = "\n".join(f"- {t}" for t in selected_topics) if selected_topics else "- Not set"

    agenda_section = AGENDA_TEMPLATE.format(
        proficiency_level=proficiency_level,
        session_focus=session_focus,
        active_agenda_item=active_agenda_item,
        weak_areas=weak_str,
        agenda_override_source=agenda_override_source,
        selected_topics=selected_topics_str,
        session_phase=session_phase,
        focus_mode="exclusive" if focus_exclusive else "guided",
    )

    retry_section = ""
    if retry_required:
        retry_section = (
            "\n\n## Retry Enforcement (Backend-Controlled)\n"
            f"- Retry is currently required (attempt {retry_attempt}).\n"
            "- Do not change topic until the learner retries.\n"
            "- Give a short explanation + corrected version + clear retry prompt.\n"
            "- Ask for an exact retry sentence, not a vague retry.\n"
            "- If learner gets stuck, provide a 2-6 word scaffold and ask them to complete the sentence."
        )

    full_prompt = f"{BASE_TUTOR_PROMPT}\n\n{agenda_section}{retry_section}"
    return build_rag_system_prompt(full_prompt, rag_context)


def build_agenda(
    proficiency_level: str,
    weak_areas: list[str],
    session_number: int,
    selected_topics: list[str] | None = None,
) -> dict:
    """
    Generate static tutor agenda for backend-controlled teaching loop.
    Returns agenda items and session focus string.

    Agenda is deterministic (no LLM).
    """
    selected_topics = [s.strip().lower() for s in (selected_topics or []) if s and s.strip()]
    if selected_topics:
        mapped: list[str] = []
        if "grammar" in selected_topics:
            mapped.extend([
                "Grammar topic 1: tense consistency in real conversation",
                "Grammar topic 2: verb forms and subject-verb agreement",
            ])
        if "tense" in selected_topics:
            mapped.append("Grammar topic: tense consistency in real conversation")
        if "verb" in selected_topics or "verbs" in selected_topics:
            mapped.append("Grammar topic: verb forms and subject-verb agreement")
        if "vocabulary" in selected_topics:
            mapped.append("Vocabulary topic: precise word choice for real-life speaking")

        if len(mapped) < 2:
            mapped.extend([
                "Grammar topic: tense consistency in real conversation",
                "Grammar topic: verb forms and subject-verb agreement",
            ])

        agenda = mapped[:2] + ["Implementation loop: learner must apply both topics in corrected speech"]
        return {
            "items": agenda,
            "focus": "User Selected Agenda",
            "session_number": session_number,
        }

    agenda = [
        "Grammar learning: tense accuracy, subject-verb agreement, and article usage",
        "Sentence structure: build clear subject-verb-object sentences and expand them naturally",
        "Correction and retry loop: fix major errors and retry until improved",
    ]

    return {
        "items": agenda,
        "focus": "Grammar Learning and Sentence Structuring",
        "session_number": session_number,
    }