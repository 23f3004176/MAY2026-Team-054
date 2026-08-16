"""
Tests for Epic 6 (AI-Powered Features).

The Gemini HTTP call itself is mocked via the `responses` library — this
sandbox's network egress doesn't include Google's API domain, and more
importantly, unit tests shouldn't depend on a live third-party service or
burn free-tier quota on every CI run. What's under test is Habitia's own
code: request construction, response parsing (including the
markdown-fence-stripping for JSON replies), and graceful degradation when
the provider is unavailable or misconfigured.

`test_forecast_*` tests hit zero mocking — forecast_finance() is genuinely
local statistics, so it's tested for real like everything else.
"""
import io
import json
import re

import responses

GEMINI_URL_PATTERN = re.compile(r"https://generativelanguage\.googleapis\.com/.*")


def _mock_gemini_text(text: str, status: int = 200):
    responses.add(
        responses.POST, GEMINI_URL_PATTERN,
        json={"candidates": [{"content": {"parts": [{"text": text}]}}]}, status=status,
    )


# ---------------------------------------------------------------------------
# Graceful degradation (no mocking needed — no key means no call is even attempted)
# ---------------------------------------------------------------------------
def test_chat_without_api_key_returns_503(client, resident_headers):
    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What are my dues?"})
    body = resp.get_json()

    assert resp.status_code == 503
    assert body["error"]["code"] == "AI_SERVICE_UNAVAILABLE"
    assert "GEMINI_API_KEY" in body["error"]["message"]


def test_chat_missing_message_returns_400(client, resident_headers):
    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={})
    assert resp.status_code == 400


# ---------------------------------------------------------------------------
# Chatbot, with the provider mocked
# ---------------------------------------------------------------------------
@responses.activate
def test_chat_with_configured_key_returns_reply(app, client, resident_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    _mock_gemini_text("You have 1 pending bill totalling INR 4500.00.")

    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What do I owe?"})
    body = resp.get_json()

    assert resp.status_code == 200
    assert "4500" in body["data"]["reply"]


@responses.activate
def test_chat_surfaces_rate_limit_as_503(app, client, resident_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    responses.add(responses.POST, GEMINI_URL_PATTERN, json={}, status=429)

    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "hi"})
    body = resp.get_json()

    assert resp.status_code == 503
    assert "rate limit" in body["error"]["message"].lower()


@responses.activate
def test_chat_handles_malformed_provider_response_as_503(app, client, resident_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    responses.add(responses.POST, GEMINI_URL_PATTERN, json={"unexpected": "shape"}, status=200)

    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "hi"})
    assert resp.status_code == 503
    assert resp.get_json()["error"]["code"] == "AI_SERVICE_UNAVAILABLE"


def test_treasurer_cannot_use_chat_wrong_endpoint_role_not_restricted(client, treasurer_headers):
    """Chat is open to all authenticated roles — sanity check it's not
    accidentally role-gated."""
    resp = client.post("/api/v1/ai/chat", headers=treasurer_headers, json={"message": "hi"})
    # 503 (no key) rather than 403 proves the role check passed.
    assert resp.status_code == 503


# ---------------------------------------------------------------------------
# Receipt scanner
# ---------------------------------------------------------------------------
@responses.activate
def test_receipt_scan_strips_markdown_fences_and_parses_json(app, client, treasurer_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    fenced = '```json\n{"vendor": "FixIt Plumbers", "amount": 2200, "expense_date": "2026-07-10", "category": "Repairs", "description": "Pipe repair"}\n```'
    _mock_gemini_text(fenced)

    data = {"file": (io.BytesIO(b"\xff\xd8\xff fake jpeg bytes"), "receipt.jpg", "image/jpeg")}
    resp = client.post("/api/v1/ai/receipts/scan", headers=treasurer_headers, data=data, content_type="multipart/form-data")
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["vendor"] == "FixIt Plumbers"
    assert body["data"]["amount"] == 2200
    assert body["data"]["category"] == "Repairs"


@responses.activate
def test_receipt_scan_normalizes_unknown_category_to_null(app, client, treasurer_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    _mock_gemini_text('{"vendor": "Unknown Shop", "amount": 500, "expense_date": null, "category": "NotARealCategory", "description": "x"}')

    data = {"file": (io.BytesIO(b"\xff\xd8\xff jpeg"), "receipt.jpg", "image/jpeg")}
    resp = client.post("/api/v1/ai/receipts/scan", headers=treasurer_headers, data=data, content_type="multipart/form-data")
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["category"] is None  # not one of the real ExpenseCategory names, so nulled out


def test_receipt_scan_rejects_disallowed_mime_type(client, treasurer_headers):
    data = {"file": (io.BytesIO(b"not an image"), "receipt.txt", "text/plain")}
    resp = client.post("/api/v1/ai/receipts/scan", headers=treasurer_headers, data=data, content_type="multipart/form-data")
    assert resp.status_code == 400


def test_receipt_scan_requires_file(client, treasurer_headers):
    resp = client.post("/api/v1/ai/receipts/scan", headers=treasurer_headers, data={}, content_type="multipart/form-data")
    assert resp.status_code == 400


def test_resident_cannot_use_receipt_scanner(client, resident_headers):
    data = {"file": (io.BytesIO(b"\xff\xd8\xff jpeg"), "r.jpg", "image/jpeg")}
    resp = client.post("/api/v1/ai/receipts/scan", headers=resident_headers, data=data, content_type="multipart/form-data")
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Forecast — zero-cost, no mocking, genuinely real statistics
# ---------------------------------------------------------------------------
def test_forecast_works_without_any_api_key_configured(client, treasurer_headers):
    """Proves the zero-cost claim: forecast needs no GEMINI_API_KEY at all."""
    resp = client.get("/api/v1/ai/finance/forecast", headers=treasurer_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["method"] in ("linear_regression", "flat_projection_insufficient_history")
    assert len(body["data"]["projected_expenses"]) == 3


def test_forecast_respects_periods_ahead_param(client, treasurer_headers):
    resp = client.get("/api/v1/ai/finance/forecast?periods_ahead=6", headers=treasurer_headers)
    assert resp.status_code == 200
    assert len(resp.get_json()["data"]["projected_expenses"]) == 6


def test_resident_cannot_view_forecast(client, resident_headers):
    resp = client.get("/api/v1/ai/finance/forecast", headers=resident_headers)
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Reports & MoM
# ---------------------------------------------------------------------------
@responses.activate
def test_financial_summary_uses_real_dashboard_data(app, client, secretary_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    _mock_gemini_text("The society collected steady dues this month against moderate maintenance spend.")

    resp = client.post("/api/v1/ai/reports/financial-summary", headers=secretary_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    assert len(body["data"]["summary"]) > 0

    # The prompt actually sent to Gemini must have included real numbers,
    # not placeholders — check the outgoing request body.
    sent_payload = json.loads(responses.calls[0].request.body)
    prompt_text = sent_payload["contents"][0]["parts"][0]["text"]
    assert "total_expenses" in prompt_text


@responses.activate
def test_mom_generation_returns_structured_json(app, client, secretary_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    _mock_gemini_text(json.dumps({
        "summary": "Committee discussed the parking policy.",
        "decisions": ["Visitor parking limited to 2 hours"],
        "action_items": [{"item": "Put up new signage", "owner": "Facilities", "due": "2026-08-01"}],
    }))

    resp = client.post(
        "/api/v1/ai/reports/mom", headers=secretary_headers,
        json={"notes": "Meeting on 20 July. Discussed visitor parking abuse. Agreed to cap visitor parking at 2 hours. Facilities to put up signage by 1 August."},
    )
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["decisions"] == ["Visitor parking limited to 2 hours"]
    assert body["data"]["action_items"][0]["owner"] == "Facilities"
    assert body["data"]["action_items"][0]["due"] == "2026-08-01"


def test_mom_generation_notes_too_short_returns_400(client, secretary_headers):
    resp = client.post("/api/v1/ai/reports/mom", headers=secretary_headers, json={"notes": "too short"})
    assert resp.status_code == 400


def test_resident_cannot_generate_mom(client, resident_headers):
    resp = client.post(
        "/api/v1/ai/reports/mom", headers=resident_headers,
        json={"notes": "Some sufficiently long meeting notes go here for validation purposes."},
    )
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Model fallback — Google retires models for newly-issued API keys, and a
# retired model 404s on generateContent while still appearing in ListModels.
# The client walks GEMINI_MODEL then GEMINI_MODEL_FALLBACKS rather than
# failing the request. See issue #43.
# ---------------------------------------------------------------------------
@responses.activate
def test_chat_falls_back_when_configured_model_is_retired(app, client, resident_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    app.config["GEMINI_MODEL"] = "gemini-2.5-flash"          # retired for new keys
    app.config["GEMINI_MODEL_FALLBACKS"] = ["gemini-flash-latest"]

    responses.add(
        responses.POST, GEMINI_URL_PATTERN,
        json={"error": {"code": 404, "message": "This model is no longer available to new users."}},
        status=404,
    )
    _mock_gemini_text("You have 1 pending bill totalling INR 4500.00.")

    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What do I owe?"})

    assert resp.status_code == 200
    assert "4500" in resp.get_json()["data"]["reply"]
    # Retired model tried first, fallback second — order matters.
    assert len(responses.calls) == 2
    assert "gemini-2.5-flash" in responses.calls[0].request.url
    assert "gemini-flash-latest" in responses.calls[1].request.url


@responses.activate
def test_chat_reports_model_names_when_every_candidate_is_retired(app, client, resident_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    app.config["GEMINI_MODEL"] = "gemini-2.5-flash"
    app.config["GEMINI_MODEL_FALLBACKS"] = ["gemini-also-gone"]

    responses.add(
        responses.POST, GEMINI_URL_PATTERN,
        json={"error": {"code": 404, "message": "not found"}}, status=404,
    )

    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What do I owe?"})
    message = resp.get_json()["error"]["message"]

    assert resp.status_code == 503
    # The old message was a bare "unexpected status (404)", which pointed at
    # nothing. The fix is always GEMINI_MODEL, so the error must say so.
    assert "GEMINI_MODEL" in message
    assert "gemini-2.5-flash" in message and "gemini-also-gone" in message


@responses.activate
def test_resolved_model_is_reused_across_requests(app, client, resident_headers):
    """The 404 probe is paid once per worker, not once per request."""
    app.config["GEMINI_API_KEY"] = "test-key"
    app.config["GEMINI_MODEL"] = "gemini-2.5-flash"
    app.config["GEMINI_MODEL_FALLBACKS"] = ["gemini-flash-latest"]

    responses.add(
        responses.POST, GEMINI_URL_PATTERN,
        json={"error": {"code": 404, "message": "gone"}}, status=404,
    )
    _mock_gemini_text("First reply.")
    _mock_gemini_text("Second reply.")

    client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What do I owe?"})
    client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "And now?"})

    # 3 calls, not 4: the second request skips the retired model entirely.
    assert len(responses.calls) == 3
    assert "gemini-2.5-flash" not in responses.calls[2].request.url


@responses.activate
def test_rate_limit_is_not_retried_against_other_models(app, client, resident_headers):
    """429 is about quota, not the model — retrying would waste the quota."""
    app.config["GEMINI_API_KEY"] = "test-key"
    app.config["GEMINI_MODEL"] = "gemini-flash-latest"
    app.config["GEMINI_MODEL_FALLBACKS"] = ["gemini-3.5-flash"]

    responses.add(responses.POST, GEMINI_URL_PATTERN, json={"error": {}}, status=429)

    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What do I owe?"})

    assert resp.status_code == 503
    assert len(responses.calls) == 1


# ---------------------------------------------------------------------------
# Thinking budget — newer Flash models bill internal reasoning against
# maxOutputTokens, so an uncapped model can return a candidate with no text.
# ---------------------------------------------------------------------------
@responses.activate
def test_thinking_budget_is_sent_by_default(app, client, resident_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    _mock_gemini_text("You owe INR 4500.00.")

    client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What do I owe?"})

    sent = json.loads(responses.calls[0].request.body)
    assert sent["generationConfig"]["thinkingConfig"] == {"thinkingBudget": 0}


@responses.activate
def test_blank_thinking_budget_omits_the_field(app, client, resident_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    app.config["GEMINI_THINKING_BUDGET"] = ""
    _mock_gemini_text("You owe INR 4500.00.")

    client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What do I owe?"})

    sent = json.loads(responses.calls[0].request.body)
    assert "thinkingConfig" not in sent["generationConfig"]


@responses.activate
def test_thinking_exhausted_budget_returns_actionable_503(app, client, resident_headers):
    app.config["GEMINI_API_KEY"] = "test-key"
    responses.add(
        responses.POST, GEMINI_URL_PATTERN,
        json={"candidates": [{"finishReason": "MAX_TOKENS", "content": {"role": "model"}}]},
        status=200,
    )

    resp = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "What do I owe?"})
    message = resp.get_json()["error"]["message"]

    assert resp.status_code == 503
    assert "GEMINI_THINKING_BUDGET" in message
