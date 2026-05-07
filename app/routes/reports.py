from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from ..extensions import db
from ..models.expense import Expense
from ..models.income import Income

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


def get_financial_summary(user_id: int, year=None, month=None) -> dict:
    """Compute financial aggregates for a user. Shared by reports and dashboard."""
    expense_q = Expense.query.filter_by(user_id=user_id)
    income_q = Income.query.filter_by(user_id=user_id)

    if year:
        expense_q = expense_q.filter(db.extract("year", Expense.date) == year)
        income_q = income_q.filter(db.extract("year", Income.date) == year)
    if month:
        expense_q = expense_q.filter(db.extract("month", Expense.date) == month)
        income_q = income_q.filter(db.extract("month", Income.date) == month)

    expenses = expense_q.all()
    incomes = income_q.all()

    total_expense = sum(e.total for e in expenses)
    total_income = sum(i.amount for i in incomes)

    expense_by_crop: dict = {}
    for e in expenses:
        expense_by_crop[e.crop_type] = expense_by_crop.get(e.crop_type, 0) + e.total

    income_by_crop: dict = {}
    for i in incomes:
        income_by_crop[i.crop_type] = income_by_crop.get(i.crop_type, 0) + i.amount

    return {
        "total_expense": total_expense,
        "total_income": total_income,
        "net_profit": total_income - total_expense,
        "expense_by_crop": expense_by_crop,
        "income_by_crop": income_by_crop,
        "expenses": expenses,
        "incomes": incomes,
    }


@reports_bp.route("/")
@login_required
def index():
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)
    summary = get_financial_summary(current_user.id, year=year, month=month)
    return render_template(
        "reports/index.html",
        **summary,
        selected_year=year,
        selected_month=month,
    )
