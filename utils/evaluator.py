"""
Evaluates a candidate's answer to an interview question using the active LLM.
"""

from utils.llm_client import call_llm_json


def evaluate_answer(role: str, question: str, question_type: str, answer: str) -> dict:
    """
    Returns a dict:
    {
        "score": int (1-10),
        "strengths": [str, ...],
        "improvements": [str, ...],
        "model_answer_tip": str,
        "feedback_summary": str
    }
    """
    prompt = f"""You are an expert interview coach evaluating a candidate's answer.

Role: {role}
Question type: {question_type}
Question: "{question}"
Candidate's answer: "{answer}"

Evaluate this answer like a real interviewer would. Be honest and constructive — \
not falsely positive, not harsh for the sake of it.

Return ONLY a JSON object with this exact structure, no other text:
{{
  "score": <integer 1-10>,
  "strengths": ["specific strength 1", "specific strength 2"],
  "improvements": ["specific actionable improvement 1", "specific actionable improvement 2"],
  "model_answer_tip": "one or two sentences on what a strong answer would include",
  "feedback_summary": "a short 2-3 sentence overall summary of the evaluation"
}}

If the answer is empty, very short, or off-topic, score it low and say so clearly \
in feedback_summary rather than inventing strengths."""

    return call_llm_json(prompt)


def generate_overall_report(role: str, qa_history: list) -> dict:
    """
    qa_history: list of dicts with keys: question, answer, score, question_type
    Returns a dict with overall feedback across the whole mock interview.
    """
    transcript = "\n\n".join(
        f"Q ({item['question_type']}): {item['question']}\n"
        f"A: {item['answer']}\n"
        f"Score given: {item['score']}/10"
        for item in qa_history
    )

    prompt = f"""You are an expert interview coach. Below is a full mock interview \
transcript for a "{role}" role, with per-question scores already assigned.

{transcript}

Write an overall performance report. Return ONLY a JSON object with this exact \
structure, no other text:
{{
  "overall_score": <integer 1-10>,
  "summary": "2-4 sentence overall impression",
  "top_strengths": ["strength 1", "strength 2", "strength 3"],
  "priority_improvements": ["improvement 1", "improvement 2", "improvement 3"],
  "readiness": "one short sentence on interview readiness (e.g. 'Ready with minor polish' / 'Needs more practice on X')"
}}"""

    return call_llm_json(prompt)
