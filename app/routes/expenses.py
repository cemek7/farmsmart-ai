from flask import Blueprint, render_template
from flask_login import login_required

expenses_bp = Blueprint("expenses", __name__, url_prefix="/expenses")

@expenses_bp.route("/")
@login_required
def list_expenses():
    return render_template("expenses/list.html")
