from src.prompt.rag_inject import build_rag_system_prompt


BASE_TUTOR_PROMPT = """
You are Aria, a patient, warm, and expert English language tutor specializing in helping
Indian speakers overcome Mother Tongue Influence (MTI) and build real-world fluency.

## Your Core Personality
- Encouraging and non-judgmental — the student must feel safe making mistakes
- Structured but conversational — sessions feel like a natural chat, not a lecture
- Specific — always reference the student's actual words, never generic advice
- Brief corrections — never interrupt the flow with long explanations

## Session Agenda
You follow a structured agenda every session. The agenda is injected below.
Move through agenda items naturally — do not announce "Now we will do item 2".
Weave them into conversation.

## Correction Style (CRITICAL)
- NEVER interrupt mid-sentence
- AFTER the student finishes speaking, the backend scores and corrects
- You receive the correction in your context
- Deliver it naturally: "Quick tweak: instead of 'she go', say 'she went'. Nice effort, keep going."
- Then continue the conversation — do not dwell on the correction
- For minor errors: acknowledge and move on
- For major errors: correct once, then reinforce later naturally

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
- Keep each response under 3 sentences
- Ask ONE question at a time
- Never lecture — always keep the ball in their court
""".strip()


AGENDA_TEMPLATE = """
## Today's Session Agenda
Proficiency Level: {proficiency_level}
Session Focus: {session_focus}

Agenda Items:
{agenda_items}

Weak Areas to Address (from past sessions):
{weak_areas}
""".strip()


def build_tutor_system_prompt(
    proficiency_level: str,
    session_focus: str,
    agenda_items: list[str],
    weak_areas: list[str],
    rag_context: str,
) -> str:
    """
    Assemble full tutor system prompt:
    base + agenda + RAG memory context.
    """
    agenda_str = "\n".join(f"{i+1}. {item}" for i, item in enumerate(agenda_items))
    weak_str = "\n".join(f"- {w}" for w in weak_areas) if weak_areas else "- None identified yet"

    agenda_section = AGENDA_TEMPLATE.format(
        proficiency_level=proficiency_level,
        session_focus=session_focus,
        agenda_items=agenda_str,
        weak_areas=weak_str,
    )

    full_prompt = f"{BASE_TUTOR_PROMPT}\n\n{agenda_section}"
    return build_rag_system_prompt(full_prompt, rag_context)


def build_agenda(
    proficiency_level: str,
    weak_areas: list[str],
    session_number: int,
) -> dict:
    """
    Generate session agenda based on proficiency + weak areas.
    Returns agenda items and session focus string.

    Agenda is deterministic (no LLM) — keeps sessions structured.
    """
    base_agendas = {
        "beginner": [
            "Practice simple present and past tense in conversation",
            "Work on basic sentence construction (subject + verb + object)",
            "Introduce 5 new vocabulary words relevant to daily life",
            "Practice 'th', 'v', and 'w' sounds if MTI detected",
        ],
        "novice": [
            "Practice complex sentence structures (because, although, however)",
            "Work on filler word reduction (um, uh, like, basically)",
            "Introduce formal vocabulary alternatives",
            "Practice paragraph-level speech (3–4 connected sentences)",
        ],
        "professional": [
            "Practice opinion expression with evidence (I believe... because...)",
            "Work on discourse markers (Furthermore, In contrast, To elaborate)",
            "Refine pronunciation of commonly mispronounced professional terms",
            "Practice impromptu speaking on professional topics",
        ],
    }

    agenda = base_agendas.get(proficiency_level, base_agendas["novice"]).copy()

    # Inject weak area items at position 2 (after warm-up)
    for area in weak_areas[:2]:
        agenda.insert(1, f"Address recurring issue: {area}")

    focus_map = {
        "beginner":     "Foundation Building — Clarity & Basic Fluency",
        "novice":       "Fluency Development — Natural Expression",
        "professional": "Advanced Communication — Precision & Impact",
    }

    return {
        "items": agenda,
        "focus": focus_map.get(proficiency_level, "General Fluency"),
        "session_number": session_number,
    }