"""
"Confidence indicators" — an honest, explainable proxy for spoken delivery
quality. This does NOT detect emotion or true confidence from voice biometrics
(no reliable open model for that exists at this tier). Instead it measures
observable, defensible signals from the transcript and timing:

  - Speaking pace (words per minute)
  - Filler word frequency ("um", "uh", "like", "you know", etc.)
  - Answer length / completeness
  - Sentiment/tone of the language used (via simple lexicon-based NLP)

These are combined into a "Delivery Confidence Score" that is clearly labeled
as a proxy, not a measurement of actual psychological confidence.
"""

import re

FILLER_WORDS = [
    "um", "uh", "umm", "uhh", "like", "you know", "sort of", "kind of",
    "basically", "actually", "literally", "i mean", "so yeah", "right?",
]

# Minimal lexicon-based sentiment scoring — avoids heavyweight model downloads
# while still giving a defensible signal. Could be swapped for a HF pipeline.
POSITIVE_WORDS = {
    "confident", "successful", "achieved", "improved", "led", "solved",
    "excited", "passionate", "proud", "effective", "strong", "great",
    "accomplished", "delivered", "collaborated", "innovative", "efficient",
}
NEGATIVE_WORDS = {
    "nervous", "unsure", "failed", "confused", "difficult", "struggled",
    "worried", "anxious", "sorry", "mistake", "weak", "problem", "stuck",
    "couldn't", "can't", "didn't know",
}


def analyze_delivery(transcript: str, duration_seconds: float) -> dict:
    """
    Returns a dict of delivery indicators:
    {
        "word_count": int,
        "duration_seconds": float,
        "words_per_minute": float,
        "filler_count": int,
        "filler_rate_per_100_words": float,
        "sentiment": "positive" | "neutral" | "negative",
        "sentiment_score": float (-1 to 1),
        "pace_assessment": str,
        "delivery_confidence_score": int (1-10),
        "notes": [str, ...]
    }
    """
    text = transcript.strip()
    words = re.findall(r"\b[\w']+\b", text.lower())
    word_count = len(words)
    duration_minutes = max(duration_seconds / 60.0, 1 / 60)  # avoid div by zero
    wpm = word_count / duration_minutes if duration_minutes > 0 else 0

    text_lower = text.lower()
    filler_count = 0
    for filler in FILLER_WORDS:
        filler_count += len(re.findall(r"\b" + re.escape(filler) + r"\b", text_lower))

    filler_rate = (filler_count / word_count * 100) if word_count > 0 else 0

    pos_hits = sum(1 for w in words if w in POSITIVE_WORDS)
    neg_hits = sum(1 for w in words if w in NEGATIVE_WORDS)
    total_hits = pos_hits + neg_hits
    sentiment_score = ((pos_hits - neg_hits) / total_hits) if total_hits > 0 else 0.0

    if sentiment_score > 0.2:
        sentiment = "positive"
    elif sentiment_score < -0.2:
        sentiment = "negative"
    else:
        sentiment = "neutral"

    notes = []

    if wpm < 100:
        pace_assessment = "Slow — may read as hesitant or under-rehearsed"
        notes.append("Try practicing the answer aloud a few times to build fluency.")
    elif wpm > 170:
        pace_assessment = "Fast — may read as rushed or nervous"
        notes.append("Slow down slightly and pause briefly between key points.")
    else:
        pace_assessment = "Good — natural conversational pace"

    if filler_rate > 8:
        notes.append(f"High filler word usage ({filler_count} instances) — try pausing silently instead of saying 'um'/'like'.")
    elif filler_rate > 3:
        notes.append("Some filler words present — minor, but worth trimming.")

    if word_count < 25:
        notes.append("Answer is quite short — consider adding a concrete example (STAR method: Situation, Task, Action, Result).")

    if sentiment == "negative":
        notes.append("Language leaned uncertain/negative — try framing challenges in terms of what you learned or achieved.")

    # Composite score: weighted combination, clamped 1-10
    score = 6.0
    if pace_assessment.startswith("Good"):
        score += 1.5
    else:
        score -= 1.0
    score -= min(filler_rate / 4, 2.5)
    score += sentiment_score * 1.5
    if word_count < 25:
        score -= 1.0
    if word_count == 0:
        score = 1

    score = max(1, min(10, round(score)))

    return {
        "word_count": word_count,
        "duration_seconds": round(duration_seconds, 1),
        "words_per_minute": round(wpm, 1),
        "filler_count": filler_count,
        "filler_rate_per_100_words": round(filler_rate, 1),
        "sentiment": sentiment,
        "sentiment_score": round(sentiment_score, 2),
        "pace_assessment": pace_assessment,
        "delivery_confidence_score": int(score),
        "notes": notes,
    }
