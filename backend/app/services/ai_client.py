"""
Thin client for Google's Gemini API (free tier) — Epic 6, Sprint 2.

Why Gemini: it has a genuinely free tier (no credit card, no expiration —
Flash/Flash-Lite models as of 2026), it's already named in the course's
suggested GenAI stack, and it's multimodal, so one API key covers both the
chatbot (text) and the receipt scanner (vision) instead of needing two
providers.

Why plain `requests` instead of the official SDK: one dependency, no SDK
version churn, and the REST contract is simple enough (POST a JSON body,
get JSON back) that a thin wrapper is easier to audit and unit-test than a
generated client.

Every public function raises AIServiceUnavailableError (503) on any
failure — missing key, network error, rate limit, or a response shape we
don't recognise — so a caller never has to distinguish "Gemini is down"
from "Gemini is misconfigured"; both mean the same thing to the rest of
the app: this one feature is temporarily unavailable, nothing else is
affected.

Swapping providers later (Groq, HuggingFace, etc.) means touching only
this file — every route calls generate_text()/generate_from_image(), never
the HTTP layer directly.
"""
import base64
import logging

import requests
from flask import current_app

from app.utils.errors import AIServiceUnavailableError

_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
logger = logging.getLogger("habitia.ai_client")


def _endpoint() -> str:
    model = current_app.config["GEMINI_MODEL"]
    logger.info("Gemini model resolved to: %s", model)
    return f"{_API_BASE}/{model}:generateContent"


def _post(payload: dict, feature: str = "default") -> dict:
    key_env = f"GEMINI_API_KEY_{feature.upper()}"
    api_key = current_app.config.get(key_env) or current_app.config.get("GEMINI_API_KEY")
    if not api_key:
        raise AIServiceUnavailableError(
            f"AI features require {key_env} or GEMINI_API_KEY to be configured (see .env.example). "
            "Get a free key with no credit card at https://aistudio.google.com."
        )

    try:
        response = requests.post(
            _endpoint(),
            params={"key": api_key},
            json=payload,
            timeout=current_app.config["GEMINI_TIMEOUT_SECONDS"],
        )
    except requests.exceptions.RequestException as exc:
        raise AIServiceUnavailableError(f"Could not reach the AI provider: {exc}") from exc

    if response.status_code == 429:
        raise AIServiceUnavailableError(
            "The AI provider's free-tier rate limit was hit. Wait a minute and try again."
        )
    if response.status_code == 401 or response.status_code == 403:
        raise AIServiceUnavailableError("The configured GEMINI_API_KEY was rejected by the provider.")
    if response.status_code == 404:
        raise AIServiceUnavailableError(
            "The configured GEMINI_MODEL is not available to this API key "
            "(the model may have been retired for new keys). "
            "Set GEMINI_MODEL=gemini-flash-latest in backend/.env and restart."
        )
    if response.status_code != 200:
        raise AIServiceUnavailableError(
            f"AI provider returned an unexpected status ({response.status_code})."
        )

    try:
        return response.json()
    except ValueError as exc:
        raise AIServiceUnavailableError("AI provider returned a response that wasn't valid JSON.") from exc


def _extract_text(response_json: dict) -> str:
    try:
        candidates = response_json["candidates"]
        if not candidates:
            raise AIServiceUnavailableError("AI provider returned no candidates (likely a safety block).")
        parts = candidates[0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts).strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise AIServiceUnavailableError("AI provider response shape was not what was expected.") from exc


def generate_text(prompt: str, system_instruction: str | None = None, temperature: float = 0.4,
                   max_output_tokens: int = 1024, feature: str = "default") -> str:
    """Plain text generation — used by the chatbot and the reports/MoM endpoints."""
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "maxOutputTokens": max_output_tokens},
    }
    if system_instruction:
        payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    return _extract_text(_post(payload, feature=feature))


def generate_from_image(image_bytes: bytes, mime_type: str, prompt: str,
                         system_instruction: str | None = None, max_output_tokens: int = 1024,
                         feature: str = "default") -> str:
    """Vision generation — used by the receipt scanner. `mime_type` must be
    one Gemini accepts (image/jpeg, image/png, image/webp, ...)."""
    encoded = base64.b64encode(image_bytes).decode("ascii")
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime_type, "data": encoded}},
                ],
            }
        ],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": max_output_tokens},
    }
    if system_instruction:
        payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    return _extract_text(_post(payload, feature=feature))
