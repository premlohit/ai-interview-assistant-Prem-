"""
LLM client wrapper — supports Gemini (default) and OpenAI.
Switch providers from the sidebar in the app; this module just
exposes one clean interface so the rest of the app doesn't care
which provider is active.
"""

import json
import streamlit as st


def get_provider():
    """Returns the currently selected provider: 'gemini' or 'openai'."""
    return st.session_state.get("provider", "gemini")


def get_api_key():
    """Returns the API key for the active provider from session state."""
    provider = get_provider()
    return st.session_state.get(f"{provider}_api_key", "")


def _call_gemini(prompt: str, api_key: str, json_mode: bool = False) -> str:
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")

    generation_config = {}
    if json_mode:
        generation_config["response_mime_type"] = "application/json"

    response = model.generate_content(prompt, generation_config=generation_config)
    return response.text


def _call_openai(prompt: str, api_key: str, json_mode: bool = False) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    kwargs = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        **kwargs,
    )
    return response.choices[0].message.content


def call_llm(prompt: str, json_mode: bool = False) -> str:
    """
    Calls the active LLM provider with the given prompt.
    Raises a RuntimeError with a friendly message if anything goes wrong,
    so the calling code can show it directly in the UI.
    """
    provider = get_provider()
    api_key = get_api_key()

    if not api_key:
        raise RuntimeError(
            f"No API key set for {provider.title()}. Add it in the sidebar first."
        )

    try:
        if provider == "gemini":
            return _call_gemini(prompt, api_key, json_mode=json_mode)
        elif provider == "openai":
            return _call_openai(prompt, api_key, json_mode=json_mode)
        else:
            raise RuntimeError(f"Unknown provider: {provider}")
    except Exception as e:
        raise RuntimeError(f"{provider.title()} API call failed: {e}")


def call_llm_json(prompt: str) -> dict:
    """
    Calls the LLM expecting a JSON response and parses it.
    Strips markdown code fences if the model wraps its JSON in them.
    """
    raw = call_llm(prompt, json_mode=True)
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```")[1]
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
    cleaned = cleaned.strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Could not parse LLM response as JSON: {e}\nRaw response: {raw[:300]}")
