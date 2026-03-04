"""Chat routes — AI chatbot endpoint."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.chat_service import process_chat_message

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("", methods=["POST"])
@jwt_required()
def chat():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message is required"}), 400

    result = process_chat_message(message, user_id)

    return jsonify({
        "response": result.get("message", ""),
        "intent": result.get("intent", "general"),
        "data": result.get("data"),
        "action_result": result.get("action_result"),
    }), 200
