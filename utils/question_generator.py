"""
Generates interview questions for a given role/level using the active LLM.
"""

from utils.llm_client import call_llm_json


def generate_questions(role: str, experience_level: str, num_questions: int = 5) -> list:
    """
    Returns a list of dicts: [{"question": str, "type": str}, ...]
    type is one of: "technical", "behavioral", "situational"
    """
    prompt = f"""You are an expert technical interviewer. Generate {num_questions} interview \
questions for a candidate applying for the role of "{role}" at a "{experience_level}" level.

Mix question types: include technical/role-specific questions, behavioral questions \
(e.g. teamwork, conflict, failure), and at least one situational question.

Return ONLY a JSON object with this exact structure, no other text:
{{
  "questions": [
    {{"question": "the question text", "type": "technical"}},
    {{"question": "the question text", "type": "behavioral"}},
    ...
  ]
}}

Make the questions specific to the role, not generic. Vary difficulty appropriately \
for the stated experience level."""

    result = call_llm_json(prompt)
    questions = result.get("questions", [])
    if not questions:
        raise RuntimeError("The AI didn't return any questions. Try again.")
    return questions
