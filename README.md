# 🎤 AI Interview Preparation Assistant

An AI-powered mock interview tool: pick a role, get tailored interview questions,
answer by text or voice, and receive instant AI feedback plus a delivery
(speaking pace / filler-word / tone) analysis.

## Features

- **Role-based question generation** — tailored to job title + experience level
- **Text or Voice mode** — type your answer, or record it and have it transcribed
- **AI evaluation** — score (1–10), strengths, improvements, model-answer tips per question
- **Delivery indicators ("confidence analysis")** — speaking pace (WPM), filler-word
  frequency, and tone, combined into a Delivery Confidence Score
- **Final report** — overall score, top strengths, priority improvements, readiness verdict
- **Switchable AI backend** — Gemini (free tier) or OpenAI, chosen in the sidebar

> **Honesty note:** the "confidence analysis" measures observable speech patterns
> (pace, filler words, sentiment of the words used) — it does not detect actual
> emotional/psychological confidence from voice biometrics. Be ready to explain this
> distinction if asked about it (e.g. in an interview about this very project).

## Project Structure

```
ai-interview-assistant/
├── app.py                       # Main Streamlit app
├── requirements.txt
└── utils/
    ├── llm_client.py            # Gemini/OpenAI provider switch
    ├── question_generator.py    # Generates interview questions
    ├── evaluator.py             # Scores answers + final report
    ├── speech_utils.py          # Speech-to-text & text-to-speech
    └── confidence_analysis.py   # Pace/filler/tone delivery scoring
```

## Setup

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

(If you're on a system that blocks global pip installs, use a virtual environment:
`python3 -m venv venv && source venv/bin/activate` first.)

### 2. Get an API key

**Option A — Gemini (recommended, free tier):**

1. Go to https://aistudio.google.com/apikey
2. Sign in with a Google account
3. Click "Create API key"
4. Copy the key — you'll paste it into the app's sidebar

Gemini's free tier is generous and has no card required for the base tier (subject
to Google's current terms — check the page for the latest limits).

**Option B — OpenAI:**

1. Go to https://platform.openai.com/api-keys
2. Sign in / create an account
3. Add a payment method under Billing (OpenAI requires this even for small usage)
4. Click "Create new secret key" and copy it

### 3. Run the app

```bash
streamlit run app.py
```

It will open at `http://localhost:8501`. Paste your API key into the sidebar,
pick a role, and start practicing.

## Notes on Voice Mode

- Voice mode uses your browser's microphone via Streamlit's built-in audio
  recorder — no extra setup needed, just allow microphone access when prompted.
- Transcription uses the free Google Web Speech API (via the `SpeechRecognition`
  library), which requires an internet connection.
- Question playback (text-to-speech) uses `gTTS`, also free and internet-based.
- Streamlit reruns the script on each interaction, so this is a **record-then-submit**
  voice flow, not a live continuous conversation — that's a deliberate, explainable
  constraint of building this in Streamlit rather than a native app.

## Tech Stack

- **Frontend/App:** Python, Streamlit
- **LLM:** Google Gemini (`gemini-2.0-flash`) or OpenAI (`gpt-4o-mini`)
- **Speech-to-Text:** SpeechRecognition (Google Web Speech API)
- **Text-to-Speech:** gTTS
- **NLP/Sentiment:** Lexicon-based scoring (see `confidence_analysis.py`) — swappable
  for a Hugging Face sentiment pipeline if you want a heavier model

## Resume / Portfolio Talking Points

- Built a multi-stage Streamlit app with session-state-driven flow (setup → interview → report)
- Integrated two swappable LLM providers behind one clean interface
- Designed prompts that reliably return structured JSON for downstream UI rendering
- Implemented a transparent, explainable proxy metric (delivery confidence) instead
  of overclaiming an emotion-detection capability — a defensible design decision
  worth discussing in interviews about the project itself
- Handled audio I/O end-to-end: record → transcribe → analyze → synthesize speech

## Possible Extensions

- Swap the lexicon sentiment for a Hugging Face transformer pipeline
- Add a per-question timer and store historical sessions (e.g. to SQLite)
- Export the final report as a PDF
- Add resume upload so questions are tailored to the candidate's actual background
