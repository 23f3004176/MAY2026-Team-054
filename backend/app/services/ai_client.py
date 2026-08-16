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

import requests
from flask import current_app

from app.utils.errors import AIServiceUnavailableError

_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

# Set to whichever model last answered successfully, so we pay the 404
# probe once per process instead of on every request. Module-level rather
# than a Flask cache because it's a property of the running worker, not of
# any request or user; each gunicorn/Celery worker resolves it once.
_resolved_model: str | None = None


def _endpoint(model: str) -> str:
    return f"{_API_BASE}/{model}:generateContent"


def _model_candidates() -> list[str]:
    """Models to try, in order, de-duplicated.

    A model Google has retired for new API keys still appears in the
    ListModels catalogue but 404s on generateContent, so the only reliable
    test is to call it. The configured model always wins; the fallbacks
    exist so a fresh clone with a new key works without editing .env.
    """
    configured = current_app.config.get("GEMINI_MODEL") or ""
    fallbacks = current_app.config.get("GEMINI_MODEL_FALLBACKS") or []

    ordered, seen = [], set()
    for model in [_resolved_model, configured, *fallbacks]:
        if model and model not in seen:
            seen.add(model)
            ordered.append(model)
    return ordered


def _apply_thinking_budget(payload: dict) -> dict:
    """Cap the model's internal reasoning, in place.

    Thinking tokens count against maxOutputTokens, so an uncapped model can
    spend the whole budget reasoning and return a candidate with no text.
    Left out entirely when GEMINI_THINKING_BUDGET is blank, which hands the
    decision back to the model.
    """
    budget = current_app.config.get("GEMINI_THINKING_BUDGET", "")
    if budget == "":
        return payload
    try:
        payload.setdefault("generationConfig", {})["thinkingConfig"] = {"thinkingBudget": int(budget)}
    except (TypeError, ValueError):
        current_app.logger.warning("Ignoring non-numeric GEMINI_THINKING_BUDGET %r.", budget)
    return payload


def _post(payload: dict, feature: str = "default") -> dict:
    global _resolved_model

    key_env = f"GEMINI_API_KEY_{feature.upper()}"
    api_key = current_app.config.get(key_env) or current_app.config.get("GEMINI_API_KEY")
    if not api_key:
        raise AIServiceUnavailableError(
            f"AI features require {key_env} or GEMINI_API_KEY to be configured (see .env.example). "
            "Get a free key with no credit card at https://aistudio.google.com."
        )

    candidates = _model_candidates()
    if not candidates:
        raise AIServiceUnavailableError(
            "No AI model is configured — set GEMINI_MODEL in .env (see .env.example)."
        )

    payload = _apply_thinking_budget(payload)

    for model in candidates:
        try:
            response = requests.post(
                _endpoint(model),
                params={"key": api_key},
                json=payload,
                timeout=current_app.config["GEMINI_TIMEOUT_SECONDS"],
            )
        except requests.exceptions.RequestException as exc:
            # A network failure says nothing about the model, so trying the
            # next one would just multiply the timeout. Fail immediately.
            raise AIServiceUnavailableError(f"Could not reach the AI provider: {exc}") from exc

        if response.status_code == 404:
            # This model is gone (or was never available to this key) —
            # try the next candidate rather than failing the request.
            current_app.logger.warning(
                "Gemini model %r is unavailable to this API key; trying the next candidate.", model
            )
            continue

        if response.status_code == 429:
            raise AIServiceUnavailableError(
                "The AI provider's free-tier rate limit was hit. Wait a minute and try again."
            )
        if response.status_code == 401 or response.status_code == 403:
            raise AIServiceUnavailableError("The configured GEMINI_API_KEY was rejected by the provider.")
        if response.status_code != 200:
            raise AIServiceUnavailableError(
                f"AI provider returned an unexpected status ({response.status_code})."
            )

        if model != _resolved_model:
            current_app.logger.info("Gemini model resolved to %r.", model)
            _resolved_model = model

        try:
            return response.json()
        except ValueError as exc:
            raise AIServiceUnavailableError(
                "AI provider returned a response that wasn't valid JSON."
            ) from exc

    # Every candidate 404'd. Naming them turns an opaque 503 into something
    # actionable — the fix is almost always a stale GEMINI_MODEL in .env.
    _resolved_model = None
    raise AIServiceUnavailableError(
        "None of the configured AI models are available to this API key "
        f"(tried: {', '.join(candidates)}). Google retires models for new keys — "
        "set GEMINI_MODEL in .env to one your key supports, e.g. gemini-flash-latest."
    )


def _extract_text(response_json: dict) -> str:
    try:
        candidates = response_json["candidates"]
        if not candidates:
            raise AIServiceUnavailableError("AI provider returned no candidates (likely a safety block).")

        # A thinking model that exhausts maxOutputTokens before writing
        # anything returns a candidate with no `parts` at all. That's a
        # budget problem, not a malformed response, so say so.
        if candidates[0].get("finishReason") == "MAX_TOKENS" and "parts" not in candidates[0].get("content", {}):
            raise AIServiceUnavailableError(
                "The AI model used its entire output budget on internal reasoning and returned no "
                "answer. Set GEMINI_THINKING_BUDGET=0 in .env, or raise the caller's token limit."
            )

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
