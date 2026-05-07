from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from ..extensions import db
from ..models.expense import Expense

expenses_bp = Blueprint("expenses", __name__, url_prefix="/expenses")


def _parse_expense_form(form) -> tuple[dict, str | None]:
    """Returns (data_dict, error_message). error_message is None if valid."""
    crop_type = form.get("crop_type", "").strip()
    if not crop_type:
        return {}, "Crop type is required."
    try:
        costs = {
            "seed_cost": float(form.get("seed_cost", 0)),
            "fertilizer_cost": float(form.get("fertilizer_cost", 0)),
            "labor_cost": float(form.get("labor_cost", 0)),
            "irrigation_cost": float(form.get("irrigation_cost", 0)),
            "transport_cost": float(form.get("transport_cost", 0)),
            "other_cost": float(form.get("other_cost", 0)),
            "farm_size": float(form["farm_size"]),
        }
    except (ValueError, KeyError) as e:
        return {}, f"Invalid numeric value: {e}"
    if any(v < 0 for k, v in costs.items() if k != "farm_size"):
        return {}, "Cost values cannot be negative."
    if costs["farm_size"] <= 0:
        return {}, "Farm size must be greater than zero."
    try:
        from datetime import datetime
        date = datetime.strptime(form["date"], "%Y-%m-%d").date()
    except (ValueError, KeyError):
        return {}, "Invalid date."
    return {"crop_type": crop_type, "date": date, **costs}, None


@expenses_bp.route("/")
@login_required
def list_expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    return render_template("expenses/list.html", expenses=expenses)


@expenses_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_expense():
    if request.method == "POST":
        data, error = _parse_expense_form(request.form)
        if error:
            flash(error, "danger")
        else:
            expense = Expense(user_id=current_user.id, **data)
            db.session.add(expense)
            db.session.commit()
            flash("Expense recorded.", "success")
            return redirect(url_for("expenses.list_expenses"))
    return render_template("expenses/form.html", expense=None, action="Add")


@expenses_bp.route("/edit/<int:expense_id>", methods=["GET", "POST"])
@login_required
def edit_expense(expense_id):
    expense = db.session.get(Expense, expense_id)
    if expense is None or expense.user_id != current_user.id:
        abort(404)
    if request.method == "POST":
        data, error = _parse_expense_form(request.form)
        if error:
            flash(error, "danger")
        else:
            for key, value in data.items():
                setattr(expense, key, value)
            db.session.commit()
            flash("Expense updated.", "success")
            return redirect(url_for("expenses.list_expenses"))
    return render_template("expenses/form.html", expense=expense, action="Edit")


@expenses_bp.route("/delete/<int:expense_id>", methods=["POST"])
@login_required
def delete_expense(expense_id):
    expense = db.session.get(Expense, expense_id)
    if expense is None or expense.user_id != current_user.id:
        abort(404)
    db.session.delete(expense)
    db.session.commit()
    flash("Expense deleted.", "info")
    return redirect(url_for("expenses.list_expenses"))
