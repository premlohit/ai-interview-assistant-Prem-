"""
AI Interview Preparation Assistant
Main Streamlit application.

Run with: streamlit run app.py
"""

import time
import streamlit as st

from utils.question_generator import generate_questions
from utils.evaluator import evaluate_answer, generate_overall_report
from utils.speech_utils import transcribe_audio, text_to_speech
from utils.confidence_analysis import analyze_delivery

st.set_page_config(
    page_title="AI Interview Prep Assistant",
    page_icon="🎤",
    layout="centered",
)

# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
defaults = {
    "provider": "gemini",
    "gemini_api_key": "",
    "openai_api_key": "",
    "stage": "setup",       # setup -> interview -> report
    "role": "",
    "experience_level": "Entry-level",
    "num_questions": 5,
    "questions": [],
    "current_index": 0,
    "qa_history": [],       # list of dicts: question, answer, type, score, eval, delivery
    "mode": "Text",         # "Text" or "Voice"
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------------------------------------------------------------------
# Sidebar — provider & API key setup
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Setup")

    provider_label = st.radio(
        "AI Provider",
        options=["Gemini", "OpenAI"],
        index=0 if st.session_state.provider == "gemini" else 1,
        help="Gemini has a generous free tier. OpenAI requires billing enabled.",
    )
    st.session_state.provider = provider_label.lower()

    if st.session_state.provider == "gemini":
        st.session_state.gemini_api_key = st.text_input(
            "Gemini API Key",
            value=st.session_state.gemini_api_key,
            type="password",
            help="Get a free key at https://aistudio.google.com/apikey",
        )
        st.caption("🔗 [Get a free Gemini API key](https://aistudio.google.com/apikey)")
    else:
        st.session_state.openai_api_key = st.text_input(
            "OpenAI API Key",
            value=st.session_state.openai_api_key,
            type="password",
            help="Get a key at https://platform.openai.com/api-keys",
        )
        st.caption("🔗 [Get an OpenAI API key](https://platform.openai.com/api-keys)")

    st.divider()
    st.caption(
        "Your API key stays only in this browser session — it is never saved to disk."
    )

    if st.session_state.stage != "setup":
        st.divider()
        if st.button("🔄 Start a new interview"):
            for key in ["stage", "questions", "current_index", "qa_history"]:
                st.session_state[key] = defaults[key]
            st.rerun()


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🎤 AI Interview Preparation Assistant")
st.caption("Practice mock interviews, get instant AI feedback, and track your delivery.")


# ---------------------------------------------------------------------------
# Stage: SETUP — pick role, level, mode
# ---------------------------------------------------------------------------
if st.session_state.stage == "setup":
    st.subheader("1. Tell me about the role")

    col1, col2 = st.columns(2)
    with col1:
        role = st.text_input("Target role", placeholder="e.g. Backend Developer, Data Analyst")
    with col2:
        experience_level = st.selectbox(
            "Experience level",
            ["Entry-level / Intern", "Junior (0-2 yrs)", "Mid-level (2-5 yrs)", "Senior (5+ yrs)"],
        )

    num_questions = st.slider("Number of questions", min_value=3, max_value=10, value=5)

    mode = st.radio(
        "Interview mode",
        ["Text", "Voice"],
        horizontal=True,
        help="Voice mode records your spoken answer and analyzes delivery (pace, fillers, tone).",
    )

    st.divider()

    if st.button("🚀 Generate Interview Questions", type="primary", use_container_width=True):
        if not role.strip():
            st.error("Please enter a target role.")
        elif not st.session_state.gemini_api_key and not st.session_state.openai_api_key:
            st.error("Add your API key in the sidebar first.")
        else:
            with st.spinner("Generating tailored interview questions..."):
                try:
                    questions = generate_questions(role, experience_level, num_questions)
                    st.session_state.role = role
                    st.session_state.experience_level = experience_level
                    st.session_state.num_questions = num_questions
                    st.session_state.mode = mode
                    st.session_state.questions = questions
                    st.session_state.current_index = 0
                    st.session_state.qa_history = []
                    st.session_state.stage = "interview"
                    st.rerun()
                except RuntimeError as e:
                    st.error(str(e))


# ---------------------------------------------------------------------------
# Stage: INTERVIEW — ask question, get answer, evaluate
# ---------------------------------------------------------------------------
elif st.session_state.stage == "interview":
    idx = st.session_state.current_index
    total = len(st.session_state.questions)

    if idx >= total:
        st.session_state.stage = "report"
        st.rerun()

    q = st.session_state.questions[idx]
    st.progress(idx / total, text=f"Question {idx + 1} of {total}")

    st.subheader(f"Q{idx + 1}. {q['question']}")
    st.caption(f"Type: {q['type'].title()}")

    if st.session_state.mode == "Voice":
        try:
            audio_bytes = text_to_speech(q["question"])
            st.audio(audio_bytes, format="audio/mp3")
        except Exception:
            st.caption("(Voice playback unavailable — read the question above.)")

    st.divider()

    answer_key = f"answer_{idx}"
    delivery_data = None

    if st.session_state.mode == "Text":
        answer = st.text_area("Your answer", key=answer_key, height=150)
    else:
        st.write("🎙️ Record your answer:")
        audio_input = st.audio_input("Record your answer", key=f"audio_{idx}")
        answer = ""
        if audio_input is not None:
            with st.spinner("Transcribing your answer..."):
                try:
                    audio_bytes = audio_input.getvalue()
                    answer = transcribe_audio(audio_bytes)
                    st.success("Transcribed:")
                    st.write(f"_{answer}_")

                    # Rough duration estimate from WAV bytes is unreliable across
                    # browsers, so we estimate using a typical bitrate-based
                    # fallback if we can't read it directly.
                    import wave
                    import io
                    try:
                        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
                            duration = wf.getnframes() / float(wf.getframerate())
                    except Exception:
                        duration = max(len(answer.split()) / 2.2, 1)  # ~130 wpm fallback

                    delivery_data = analyze_delivery(answer, duration)
                except RuntimeError as e:
                    st.error(str(e))

    st.divider()

    if st.button("✅ Submit Answer", type="primary", use_container_width=True, disabled=not answer):
        with st.spinner("Evaluating your answer..."):
            try:
                eval_result = evaluate_answer(
                    st.session_state.role, q["question"], q["type"], answer
                )
                st.session_state.qa_history.append({
                    "question": q["question"],
                    "question_type": q["type"],
                    "answer": answer,
                    "score": eval_result.get("score", 0),
                    "eval": eval_result,
                    "delivery": delivery_data,
                })
                st.session_state.current_index += 1
                st.rerun()
            except RuntimeError as e:
                st.error(str(e))

    if answer is False or not answer:
        st.caption("Enter or record an answer to continue.")

    # Show feedback for the previous question if just submitted (handled via history)


# ---------------------------------------------------------------------------
# Stage: REPORT — final summary
# ---------------------------------------------------------------------------
elif st.session_state.stage == "report":
    st.subheader("📊 Interview Report")

    history = st.session_state.qa_history

    if not history:
        st.warning("No answers were recorded.")
    else:
        with st.spinner("Compiling your overall performance report..."):
            try:
                overall = generate_overall_report(st.session_state.role, [
                    {
                        "question": h["question"],
                        "answer": h["answer"],
                        "score": h["score"],
                        "question_type": h["question_type"],
                    }
                    for h in history
                ])
            except RuntimeError as e:
                overall = None
                st.error(str(e))

        if overall:
            col1, col2 = st.columns([1, 2])
            with col1:
                st.metric("Overall Score", f"{overall.get('overall_score', '–')}/10")
            with col2:
                st.info(overall.get("readiness", ""))

            st.write(overall.get("summary", ""))

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**✅ Top Strengths**")
                for s in overall.get("top_strengths", []):
                    st.markdown(f"- {s}")
            with c2:
                st.markdown("**🎯 Priority Improvements**")
                for s in overall.get("priority_improvements", []):
                    st.markdown(f"- {s}")

        st.divider()
        st.subheader("Question-by-Question Breakdown")

        avg_delivery = None
        delivery_scores = [h["delivery"]["delivery_confidence_score"] for h in history if h.get("delivery")]
        if delivery_scores:
            avg_delivery = sum(delivery_scores) / len(delivery_scores)
            st.metric("Average Delivery Confidence Score", f"{avg_delivery:.1f}/10")
            st.caption(
                "Delivery Confidence Score is a proxy based on speaking pace, filler-word "
                "frequency, and language tone — not a measurement of actual emotional state."
            )

        for i, h in enumerate(history):
            with st.expander(f"Q{i + 1} ({h['question_type']}) — Score: {h['score']}/10"):
                st.markdown(f"**Question:** {h['question']}")
                st.markdown(f"**Your answer:** {h['answer']}")

                ev = h["eval"]
                st.markdown(f"**Feedback:** {ev.get('feedback_summary', '')}")

                colA, colB = st.columns(2)
                with colA:
                    st.markdown("**Strengths**")
                    for s in ev.get("strengths", []):
                        st.markdown(f"- {s}")
                with colB:
                    st.markdown("**Improvements**")
                    for s in ev.get("improvements", []):
                        st.markdown(f"- {s}")

                if ev.get("model_answer_tip"):
                    st.markdown(f"💡 **Tip:** {ev['model_answer_tip']}")

                if h.get("delivery"):
                    d = h["delivery"]
                    st.markdown("---")
                    st.markdown("**🎙️ Delivery Indicators**")
                    dcol1, dcol2, dcol3 = st.columns(3)
                    dcol1.metric("Pace (wpm)", d["words_per_minute"])
                    dcol2.metric("Filler words", d["filler_count"])
                    dcol3.metric("Delivery score", f"{d['delivery_confidence_score']}/10")
                    st.caption(d["pace_assessment"])
                    for note in d["notes"]:
                        st.caption(f"• {note}")

        st.divider()
        if st.button("🔄 Practice Again", type="primary", use_container_width=True):
            for key in ["stage", "questions", "current_index", "qa_history"]:
                st.session_state[key] = defaults[key]
            st.rerun()
