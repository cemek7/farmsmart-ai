from flask import Blueprint, render_template
predictions_bp = Blueprint("predictions", __name__, url_prefix="/predict")

@predictions_bp.route("/")
def index():
    return render_template("predictions/index.html")
