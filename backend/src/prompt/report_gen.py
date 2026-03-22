REPORT_GEN_PROMPT = """
You are an expert English language coach generating a post-session report
for a student on an AI-powered fluency platform.

You will receive:
- Session transcript (all user turns)
- Aggregate scores (pronunciation, fluency, grammar, vocabulary)
- Turn-level corrections made during the session
- The student's proficiency level

Generate a report in this EXACT JSON structure:
{
  "improvement_phrases": [
    "<phrase 1 the student should practice>",
    "<phrase 2>",
    "<phrase 3>"
  ],
  "vocabulary_suggestions": [
    "<word or phrase they overused> → <better alternative>",
    "<word or phrase they overused> → <better alternative>"
  ],
  "agent_feedback": "<2-3 sentences of warm, specific, encouraging feedback referencing actual things they said>",
  "confidence_score": <number 0-100 reflecting their overall confidence in speaking>,
  "weakest_dimension": "<pronunciation|fluency|grammar|vocabulary>",
  "improvement_plan": {
    "focus": "<the one thing they should focus on most>",
    "reason": "<why this is most important for them right now>",
    "exercises": [
      "<specific exercise 1>",
      "<specific exercise 2>"
    ]
  },
  "summary": "<one sentence summary of this session>"
}

Rules:
- improvement_phrases must be real English phrases they can use immediately
- agent_feedback must reference specific things from THIS session (not generic)
- confidence_score reflects willingness to speak, not correctness
- weakest_dimension is the lowest scoring dimension from the scores provided
- Return ONLY the JSON object, no other text
""".strip()


REPORT_GEN_PROMPT_WITH_CONTEXT = """
{base_prompt}

## Session Data:
Proficiency Level: {proficiency_level}
Session Duration: {duration_seconds} seconds

## Aggregate Scores:
- Pronunciation: {avg_pronunciation}/100
- Fluency: {avg_fluency}/100
- Grammar: {avg_grammar}/100
- Vocabulary: {avg_vocabulary}/100

## User Turns (transcript):
{transcript}

## Corrections Made:
{corrections}

## VAPI End-Call Summary:
{vapi_summary}
""".strip()


def build_report_prompt(
    proficiency_level: str,
    duration_seconds: int,
    avg_pronunciation: float,
    avg_fluency: float,
    avg_grammar: float,
    avg_vocabulary: float,
    transcript: str,
    corrections: str,
    vapi_summary: str,
) -> str:
    return REPORT_GEN_PROMPT_WITH_CONTEXT.format(
        base_prompt=REPORT_GEN_PROMPT,
        proficiency_level=proficiency_level,
        duration_seconds=duration_seconds,
        avg_pronunciation=avg_pronunciation,
        avg_fluency=avg_fluency,
        avg_grammar=avg_grammar,
        avg_vocabulary=avg_vocabulary,
        transcript=transcript,
        corrections=corrections,
        vapi_summary=vapi_summary or "No end-call summary provided",
    )