"""
Dual AI client:
- DeepSeek API for text features (Chatbot, Reports, MoM)
- Google Gemini API for vision features (Receipt Scanner)

Every public function raises AIServiceUnavailableError (503) on any failure.
"""
import base64
import logging

import requests
from flask import current_app

from app.utils.errors import AIServiceUnavailableError

_DEEPSEEK_API_BASE = "https://api.deepseek.com"
_GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

logger = logging.getLogger("habitia.ai_client")


def _post_deepseek(payload: dict) -> dict:
    api_key = current_app.config.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise AIServiceUnavailableError("DeepSeek API key is not configured in the environment.")
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            f"{_DEEPSEEK_API_BASE}/chat/completions",
            headers=headers,
            json=payload,
            timeout=current_app.config.get("GEMINI_TIMEOUT_SECONDS", 30),
        )
    except requests.exceptions.RequestException as exc:
        raise AIServiceUnavailableError(f"Could not reach DeepSeek API: {exc}") from exc

    if response.status_code == 429:
        raise AIServiceUnavailableError(
            "DeepSeek API rate limit was hit. Wait a minute and try again."
        )
    if response.status_code == 401 or response.status_code == 403:
        raise AIServiceUnavailableError(f"The configured DeepSeek API key was rejected: {response.text}")
    if response.status_code != 200:
        raise AIServiceUnavailableError(
            f"DeepSeek returned an unexpected status ({response.status_code}): {response.text}"
        )

    try:
        return response.json()
    except ValueError as exc:
        raise AIServiceUnavailableError("DeepSeek returned a response that wasn't valid JSON.") from exc


def _post_gemini(payload: dict, feature: str = "default") -> dict:
    if feature == "financial_report":
        api_key = "AQ.Ab8RN6KvW0SHl5MlwseRwq7wevdxoHArT8tqjfL87x4ZqgJ6SQ"
    else:
        # Default/receipt scanner
        api_key = "AQ.Ab8RN6JCNoUlwPA7yDKRXUyeLVCeid27kDlSDSZIaOprmiBuDA"

    model = current_app.config.get("GEMINI_MODEL", "gemini-flash-latest")
    endpoint = f"{_GEMINI_API_BASE}/{model}:generateContent"

    try:
        response = requests.post(
            endpoint,
            params={"key": api_key},
            json=payload,
            timeout=current_app.config.get("GEMINI_TIMEOUT_SECONDS", 30),
        )
    except requests.exceptions.RequestException as exc:
        raise AIServiceUnavailableError(f"Could not reach Gemini API: {exc}") from exc

    if response.status_code == 429:
        raise AIServiceUnavailableError(
            "Gemini free-tier rate limit was hit. Wait a minute and try again."
        )
    if response.status_code == 401 or response.status_code == 403:
        raise AIServiceUnavailableError(f"The configured Gemini API key was rejected: {response.text}")
    if response.status_code == 404:
        raise AIServiceUnavailableError(
            "The configured GEMINI_MODEL is not available to this API key."
        )
    if response.status_code != 200:
        raise AIServiceUnavailableError(
            f"Gemini returned an unexpected status ({response.status_code}): {response.text}"
        )

    try:
        return response.json()
    except ValueError as exc:
        raise AIServiceUnavailableError("Gemini returned a response that wasn't valid JSON.") from exc


def generate_text(prompt: str, system_instruction: str | None = None, temperature: float = 0.4,
                   max_output_tokens: int = 1024, feature: str = "default") -> str:
    """Plain text generation.
    Routes all text generation (Chatbot, MoM, Financial Report) to DeepSeek."""
    
    messages = []
    if system_instruction:
        messages.append({"role": "system", "content": system_instruction})
    messages.append({"role": "user", "content": prompt})
    
    payload = {
        "model": "deepseek-chat",
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_output_tokens,
    }

    response_json = _post_deepseek(payload)
    
    try:
        choices = response_json.get("choices", [])
        if not choices:
            raise AIServiceUnavailableError("DeepSeek returned no choices.")
        return choices[0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise AIServiceUnavailableError(f"DeepSeek response shape was not what was expected: {exc}") from exc


def generate_from_image(image_bytes: bytes, mime_type: str, prompt: str,
                         system_instruction: str | None = None, max_output_tokens: int = 1024,
                         feature: str = "default") -> str:
    """Vision generation — used by the receipt scanner.
    Uses Google Gemini, since it supports multimodal."""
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

    response_json = _post_gemini(payload, feature=feature)
    
    try:
        candidates = response_json.get("candidates", [])
        if not candidates:
            raise AIServiceUnavailableError("Gemini returned no candidates (likely a safety block).")
        parts = candidates[0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts).strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise AIServiceUnavailableError(f"Gemini response shape was not what was expected: {exc}") from exc

