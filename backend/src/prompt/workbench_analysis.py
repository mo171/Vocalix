WORD_TIP_PROMPT = """
You are a pronunciation coach for Indian English speakers.

Given a word that was mispronounced and its phonemes,
generate a SHORT, specific, actionable tip.

Return ONLY a JSON object:
{
  "tip": "<one sentence tip under 15 words>"
}

Rules:
- Be specific to the phoneme issue (e.g. 'th' sound, retroflex 't')
- Reference tongue/teeth/lip position when relevant
- Warm and encouraging tone
- Return ONLY the JSON object
""".strip()


BATCH_TIPS_PROMPT = """
You are a pronunciation coach for Indian English speakers.

Given a list of mispronounced words with their phonemes,
generate a SHORT tip for each.

Return ONLY a JSON object:
{
  "tips": {
    "<word>": "<one sentence tip under 15 words>",
    "<word>": "<one sentence tip under 15 words>"
  }
}

Rules:
- Only include words from the input list
- Be specific to the phoneme issue
- Reference articulation position when relevant
- Return ONLY the JSON object
""".strip()


def build_batch_tips_prompt(
    words: list[dict],
) -> str:
    """
    Build prompt for batch tip generation.
    words: [{"word": str, "phonemes": str}]
    """
    word_list = "\n".join(
        f"- {w['word']}: {w.get('phonemes', 'unknown phonemes')}"
        for w in words
    )
    return f"{BATCH_TIPS_PROMPT}\n\nMispronounced words:\n{word_list}"