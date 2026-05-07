from flask import Blueprint, render_template
from flask_login import login_required, current_user
from ..models.prediction import Prediction
from ..ml.predict import get_model_for_user
from ..routes.reports import get_financial_summary

dashboard_bp = Blueprint("dashboard", __name__)

TIER_LABELS = {
    "personal":  "Your Personal Model",
    "community": "Community Model",
    "baseline":  "Baseline Model",
}


@dashboard_bp.route("/")
@login_required
def index():
    uid = current_user.id

    summary = get_financial_summary(uid)
    predictions = Prediction.query.filter_by(user_id=uid).order_by(
        Prediction.created_at.desc()
    ).limit(5).all()

    paired_count = sum(1 for i in summary["incomes"] if i.is_paired)
    _, current_tier = get_model_for_user(uid)

    monthly_data: dict = {}
    for e in summary["expenses"]:
        key = e.date.strftime("%Y-%m")
        monthly_data.setdefault(key, {"expense": 0, "income": 0})
        monthly_data[key]["expense"] += e.total
    for i in summary["incomes"]:
        key = i.date.strftime("%Y-%m")
        monthly_data.setdefault(key, {"expense": 0, "income": 0})
        monthly_data[key]["income"] += i.amount

    return render_template(
        "dashboard/index.html",
        total_expense=summary["total_expense"],
        total_income=summary["total_income"],
        net_profit=summary["net_profit"],
        recent_expenses=summary["expenses"][:5],
        recent_incomes=summary["incomes"][:5],
        predictions=predictions,
        monthly_data=dict(sorted(monthly_data.items())),
        expense_count=len(summary["expenses"]),
        income_count=len(summary["incomes"]),
        paired_count=paired_count,
        current_tier=current_tier,
        tier_labels=TIER_LABELS,
    )
