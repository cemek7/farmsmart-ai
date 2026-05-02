from flask import Blueprint
predictions_bp = Blueprint("predictions", __name__, url_prefix="/predict")
