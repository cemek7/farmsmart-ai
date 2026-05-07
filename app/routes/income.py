from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from ..extensions import db
from ..models.income import Income
from ..models.expense import Expense
from ..ml.train_models import maybe_retrain_user
from datetime import datetime

income_bp = Blueprint("income", __name__, url_prefix="/income")


@income_bp.route("/")
@login_required
def list_income():
    records = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc()).all()
    return render_template("income/list.html", records=records)


@income_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_income():
    user_expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()

    if request.method == "POST":
        crop_type = request.form.get("crop_type", "").strip()
        if not crop_type:
            flash("Crop type is required.", "danger")
            return render_template("income/form.html", record=None, action="Add", expenses=user_expenses)
        try:
            amount = float(request.form["amount"])
            quantity = float(request.form["quantity"])
            if amount <= 0 or quantity <= 0:
                flash("Amount and quantity must be positive.", "danger")
                return render_template("income/form.html", record=None, action="Add", expenses=user_expenses)
            date = datetime.strptime(request.form["date"], "%Y-%m-%d").date()
        except (ValueError, KeyError) as e:
            flash(f"Invalid input: {e}", "danger")
            return render_template("income/form.html", record=None, action="Add", expenses=user_expenses)

        raw_expense_id = request.form.get("expense_id", "").strip()
        try:
            expense_id = int(raw_expense_id) if raw_expense_id else None
        except ValueError:
            expense_id = None
        if expense_id is not None:
            exp = db.session.get(Expense, expense_id)
            if exp is None or exp.user_id != current_user.id:
                expense_id = None  # silently reject cross-user link

        record = Income(
            user_id=current_user.id,
            crop_type=crop_type,
            amount=amount,
            quantity=quantity,
            date=date,
            expense_id=expense_id,
        )
        db.session.add(record)
        db.session.commit()

        maybe_retrain_user(current_user.id)

        if expense_id:
            flash("Income recorded and linked for AI training.", "success")
        else:
            flash("Income recorded. Link to an expense season to improve AI predictions.", "info")
        return redirect(url_for("income.list_income"))

    return render_template("income/form.html", record=None, action="Add", expenses=user_expenses)


@income_bp.route("/edit/<int:income_id>", methods=["GET", "POST"])
@login_required
def edit_income(income_id):
    record = db.session.get(Income, income_id)
    if record is None or record.user_id != current_user.id:
        abort(404)
    user_expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()

    if request.method == "POST":
        crop_type = request.form.get("crop_type", "").strip()
        if not crop_type:
            flash("Crop type is required.", "danger")
            return render_template("income/form.html", record=record, action="Edit", expenses=user_expenses)
        try:
            amount = float(request.form["amount"])
            quantity = float(request.form["quantity"])
            if amount <= 0 or quantity <= 0:
                flash("Amount and quantity must be positive.", "danger")
                return render_template("income/form.html", record=record, action="Edit", expenses=user_expenses)
            date = datetime.strptime(request.form["date"], "%Y-%m-%d").date()
        except (ValueError, KeyError) as e:
            flash(f"Invalid input: {e}", "danger")
            return render_template("income/form.html", record=record, action="Edit", expenses=user_expenses)

        raw_expense_id = request.form.get("expense_id", "").strip()
        try:
            expense_id = int(raw_expense_id) if raw_expense_id else None
        except ValueError:
            expense_id = None
        if expense_id is not None:
            exp = db.session.get(Expense, expense_id)
            if exp is None or exp.user_id != current_user.id:
                expense_id = None

        record.crop_type = crop_type
        record.amount = amount
        record.quantity = quantity
        record.date = date
        record.expense_id = expense_id
        db.session.commit()

        maybe_retrain_user(current_user.id)
        flash("Income updated.", "success")
        return redirect(url_for("income.list_income"))

    return render_template("income/form.html", record=record, action="Edit", expenses=user_expenses)


@income_bp.route("/delete/<int:income_id>", methods=["POST"])
@login_required
def delete_income(income_id):
    record = db.session.get(Income, income_id)
    if record is None or record.user_id != current_user.id:
        abort(404)
    db.session.delete(record)
    db.session.commit()
    flash("Income deleted.", "info")
    return redirect(url_for("income.list_income"))
