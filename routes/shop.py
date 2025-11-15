from flask import Blueprint, request, jsonify
from chatbot_integration.chatbot_service import get_chatbot_response
from database import get_all_products

shop_bp = Blueprint("shop", __name__, url_prefix="/shop")

@shop_bp.route("/chatbot", methods=["POST"])
def chatbot():
    data = request.get_json() or {}
    msg = data.get("message", "")
    history = data.get("history", [])

    products = get_all_products()

    reply = get_chatbot_response(msg, history, products)
    return jsonify({"response": reply})
