"""
Speech utilities: transcribe recorded audio to text, and convert
question text to speech for playback.
"""

import io
import tempfile
import os


def transcribe_audio(audio_bytes: bytes) -> str:
    """
    Transcribes audio bytes (WAV) to text using speech_recognition's
    Google Web Speech API (free, no key required for limited use).
    Returns the transcript, or raises RuntimeError on failure.
    """
    import speech_recognition as sr

    recognizer = sr.Recognizer()

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        with sr.AudioFile(tmp_path) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data)
        return text
    except sr.UnknownValueError:
        raise RuntimeError("Couldn't understand the audio. Try speaking clearly and re-recording.")
    except sr.RequestError as e:
        raise RuntimeError(f"Speech recognition service error: {e}")
    finally:
        os.unlink(tmp_path)


def text_to_speech(text: str) -> bytes:
    """
    Converts text to speech audio bytes (MP3) using gTTS.
    """
    from gtts import gTTS

    tts = gTTS(text=text, lang="en")
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf.read()
