from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from ..extensions import db
from ..models.expense import Expense
from datetime import datetime

expenses_bp = Blueprint("expenses", __name__, url_prefix="/expenses")


@expenses_bp.route("/")
@login_required
def list_expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    return render_template("expenses/list.html", expenses=expenses)


@expenses_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_expense():
    if request.method == "POST":
        try:
            expense = Expense(
                user_id=current_user.id,
                crop_type=request.form["crop_type"].strip(),
                seed_cost=float(request.form.get("seed_cost", 0)),
                fertilizer_cost=float(request.form.get("fertilizer_cost", 0)),
                labor_cost=float(request.form.get("labor_cost", 0)),
                irrigation_cost=float(request.form.get("irrigation_cost", 0)),
                transport_cost=float(request.form.get("transport_cost", 0)),
                other_cost=float(request.form.get("other_cost", 0)),
                farm_size=float(request.form["farm_size"]),
                date=datetime.strptime(request.form["date"], "%Y-%m-%d").date(),
            )
            db.session.add(expense)
            db.session.commit()
            flash("Expense recorded.", "success")
            return redirect(url_for("expenses.list_expenses"))
        except (ValueError, KeyError) as e:
            flash(f"Invalid input: {e}", "danger")

    return render_template("expenses/form.html", expense=None, action="Add")


@expenses_bp.route("/edit/<int:expense_id>", methods=["GET", "POST"])
@login_required
def edit_expense(expense_id):
    expense = db.session.get(Expense, expense_id)
    if expense is None or expense.user_id != current_user.id:
        abort(404)

    if request.method == "POST":
        try:
            expense.crop_type = request.form["crop_type"].strip()
            expense.seed_cost = float(request.form.get("seed_cost", 0))
            expense.fertilizer_cost = float(request.form.get("fertilizer_cost", 0))
            expense.labor_cost = float(request.form.get("labor_cost", 0))
            expense.irrigation_cost = float(request.form.get("irrigation_cost", 0))
            expense.transport_cost = float(request.form.get("transport_cost", 0))
            expense.other_cost = float(request.form.get("other_cost", 0))
            expense.farm_size = float(request.form["farm_size"])
            expense.date = datetime.strptime(request.form["date"], "%Y-%m-%d").date()
            db.session.commit()
            flash("Expense updated.", "success")
            return redirect(url_for("expenses.list_expenses"))
        except (ValueError, KeyError) as e:
            flash(f"Invalid input: {e}", "danger")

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
