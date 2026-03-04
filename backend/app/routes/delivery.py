"""Delivery history routes."""

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.delivery import DeliveryHistory

delivery_bp = Blueprint("delivery", __name__)


@delivery_bp.route("/history", methods=["GET"])
@jwt_required()
def get_delivery_history():
    user_id = int(get_jwt_identity())

    deliveries = DeliveryHistory.query.filter_by(user_id=user_id)\
        .order_by(DeliveryHistory.timestamp.desc()).all()

    return jsonify({
        "deliveries": [d.to_dict() for d in deliveries],
        "count": len(deliveries),
    }), 200
