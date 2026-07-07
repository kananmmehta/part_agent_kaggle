"""
llm_client.py
-------------
Thin wrapper around the Gemini API so every agent calls the model the same
way (same model name, same retry/backoff behavior, same key handling).

Swap MODEL_NAME below if you have access to a different Gemini model.
"""

import google.generativeai as genai
from security import get_api_key, retry_with_backoff
import os

MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

_configured = False


def _ensure_configured():
    global _configured
    if not _configured:
        genai.configure(api_key=get_api_key())
        _configured = True


@retry_with_backoff(max_attempts=3, base_delay=1.5)
def generate(system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
    """Send a single-turn prompt to Gemini and return the text response."""
    _ensure_configured()
    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        system_instruction=system_prompt,
    )
    response = model.generate_content(
        user_prompt,
        generation_config=genai.types.GenerationConfig(temperature=temperature),
    )
    return response.text
