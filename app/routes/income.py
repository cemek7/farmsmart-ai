from flask import Blueprint, render_template
income_bp = Blueprint("income", __name__, url_prefix="/income")

@income_bp.route("/")
def list_income():
    return render_template("income/list.html")
