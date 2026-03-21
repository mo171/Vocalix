TASK_GEN_PROMPT = """
You are generating exactly 3 personalized daily practice tasks for an English
language learner based on their session performance.

You will receive their weakest dimension and session corrections.

Return ONLY this exact JSON structure — 3 tasks, one per category:
{
  "tasks": [
    {
      "category": "pronunciation_practice",
      "title": "<short task title>",
      "description": "<1-2 sentence specific task description>",
      "workbench_sentence": "<an English sentence they should record in the AudioWorkbench>",
      "xp_reward": 30
    },
    {
      "category": "confidence_building",
      "title": "<short task title>",
      "description": "<1-2 sentence specific task description>",
      "workbench_sentence": null,
      "xp_reward": 20
    },
    {
      "category": "general_speaking_tips",
      "title": "<short task title>",
      "description": "<1-2 sentence specific task description>",
      "workbench_sentence": null,
      "xp_reward": 20
    }
  ]
}

Rules:
- Exactly 3 tasks — one per category, in this order
- Tasks must be specific to THIS student's weak areas
- pronunciation_practice task must include a workbench_sentence
  (a real English sentence targeting their weak phonemes)
- confidence_building must be a speaking exercise (real-world scenario)
- general_speaking_tips must be an actionable tip they can apply immediately
- Return ONLY the JSON object
""".strip()


TASK_GEN_PROMPT_WITH_CONTEXT = """
{base_prompt}

## Student Context:
Proficiency Level: {proficiency_level}
Weakest Dimension: {weakest_dimension}
Weak Phonemes: {weak_phonemes}
Recurring Grammar Errors: {grammar_errors}
Vocabulary Gaps: {vocabulary_gaps}
""".strip()


def build_task_prompt(
    proficiency_level: str,
    weakest_dimension: str,
    weak_phonemes: list[str],
    grammar_errors: list[str],
    vocabulary_gaps: list[str],
) -> str:
    return TASK_GEN_PROMPT_WITH_CONTEXT.format(
        base_prompt=TASK_GEN_PROMPT,
        proficiency_level=proficiency_level,
        weakest_dimension=weakest_dimension,
        weak_phonemes=", ".join(weak_phonemes) if weak_phonemes else "none identified",
        grammar_errors=", ".join(grammar_errors) if grammar_errors else "none identified",
        vocabulary_gaps=", ".join(vocabulary_gaps) if vocabulary_gaps else "none identified",
    )