"""
AI-Powered Features routes — Epic 6 (Sprint 2).

    POST /api/v1/ai/chat                       chatbot (all roles)
    POST /api/v1/ai/receipts/scan               receipt scanner (treasurer, secretary)
    GET  /api/v1/ai/finance/forecast            forecast — zero-cost, no external call (treasurer, secretary, committee)
    POST /api/v1/ai/reports/financial-summary   reports (secretary, committee)
    POST /api/v1/ai/reports/mom                 MoM generator (secretary, committee)

Every endpoint here degrades to a 503 AI_SERVICE_UNAVAILABLE (not a crash,
not a 500) if GEMINI_API_KEY isn't set — see app/services/ai_client.py.
"""
from flask import Blueprint, current_app, request

from app.models import User
from app.schemas.ai import ChatMessageSchema, ForecastQuerySchema, MomGenerateSchema
from app.services import ai_service, rate_limit_service
from app.utils.decorators import any_authenticated_user, current_user_id, roles_required
from app.utils.errors import RateLimitError
from app.utils.responses import ok

bp = Blueprint("ai", __name__, url_prefix="/api/v1/ai")

chat_message_schema = ChatMessageSchema()
mom_generate_schema = MomGenerateSchema()
forecast_query_schema = ForecastQuerySchema()


@bp.route("/chat", methods=["POST"])
@any_authenticated_user
def chat():
    data = chat_message_schema.load(request.get_json(silent=True) or {})

    user_id = current_user_id()
    limit = current_app.config["AI_CHAT_RATE_LIMIT_PER_HOUR"]
    allowed = rate_limit_service.check_and_increment(f"ratelimit:ai_chat:{user_id}", limit=limit, window_seconds=3600)
    if not allowed:
        raise RateLimitError(f"AI chat is limited to {limit} messages per hour. Please try again later.")

    user = User.query.get(user_id)
    reply = ai_service.chat(data["message"], user)
    return ok(data={"reply": reply})


@bp.route("/receipts/scan", methods=["POST"])
@roles_required("treasurer", "secretary")
def scan_receipt():
    extracted = ai_service.scan_receipt(request.files.get("file"))
    return ok(data=extracted)


@bp.route("/finance/forecast", methods=["GET"])
@roles_required("treasurer", "secretary", "committee")
def forecast_finance():
    query = forecast_query_schema.load(request.args.to_dict())
    result = ai_service.forecast_finance(periods_ahead=query["periods_ahead"])
    return ok(data=result)


@bp.route("/reports/financial-summary", methods=["POST"])
@roles_required("secretary", "committee")
def financial_summary():
    summary = ai_service.financial_summary()
    return ok(data={"summary": summary})


@bp.route("/reports/mom", methods=["POST"])
@roles_required("secretary", "committee")
def generate_mom():
    data = mom_generate_schema.load(request.get_json(silent=True) or {})
    mom = ai_service.generate_mom(data["notes"])
    return ok(data=mom)
