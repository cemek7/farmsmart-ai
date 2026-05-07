from flask import Blueprint, render_template
from flask_login import login_required

income_bp = Blueprint("income", __name__, url_prefix="/income")

@income_bp.route("/")
@login_required
def list_income():
    return render_template("income/list.html")
