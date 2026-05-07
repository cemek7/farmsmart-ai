from flask import Blueprint, render_template, request, flash
from flask_login import login_required, current_user
from ..extensions import db
from ..models.prediction import Prediction
from ..ml.train_models import CROP_ENCODER
from ..ml.predict import predict_revenue, get_model_for_user

CROP_TYPES = list(CROP_ENCODER.keys())

predictions_bp = Blueprint("predictions", __name__, url_prefix="/predict")

TIER_LABELS = {
    "personal":  ("success", "Your Personal Model", "Trained on your own harvest history."),
    "community": ("info",    "Community Model",      "Trained on all farmers' paired records."),
    "baseline":  ("warning", "Baseline Model",       "Based on published Nigerian crop yield data. Link harvests to expenses to improve accuracy."),
}


@predictions_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    result = None
    _, current_tier = get_model_for_user(current_user.id)
    history = Prediction.query.filter_by(user_id=current_user.id).order_by(
        Prediction.created_at.desc()
    ).limit(10).all()

    if current_tier is None:
        flash("No model available. Run: python app/ml/train_baseline.py", "warning")
        return render_template("predictions/index.html",
                               result=None, history=history, crops=CROP_TYPES,
                               current_tier=None, tier_labels=TIER_LABELS)

    if request.method == "POST":
        try:
            seed_cost = float(request.form.get("seed_cost", 0))
            fertilizer_cost = float(request.form.get("fertilizer_cost", 0))
            labor_cost = float(request.form.get("labor_cost", 0))
            irrigation_cost = float(request.form.get("irrigation_cost", 0))
            transport_cost = float(request.form.get("transport_cost", 0))
            farm_size = float(request.form["farm_size"])
            crop_type = request.form["crop_type"].strip().lower()

            if farm_size <= 0:
                flash("Farm size must be positive.", "danger")
                return render_template("predictions/index.html",
                                       result=None, history=history, crops=CROP_TYPES,
                                       current_tier=current_tier, tier_labels=TIER_LABELS)

            revenue, profit, tier = predict_revenue(
                current_user.id, seed_cost, fertilizer_cost, labor_cost,
                irrigation_cost, transport_cost, farm_size, crop_type
            )

            record = Prediction(
                user_id=current_user.id,
                crop_type=crop_type,
                seed_cost=seed_cost,
                fertilizer_cost=fertilizer_cost,
                labor_cost=labor_cost,
                irrigation_cost=irrigation_cost,
                transport_cost=transport_cost,
                farm_size=farm_size,
                predicted_revenue=revenue,
                predicted_profit=profit,
                model_tier=tier,
            )
            db.session.add(record)
            db.session.commit()
            history = Prediction.query.filter_by(user_id=current_user.id).order_by(
                Prediction.created_at.desc()
            ).limit(10).all()

            result = {"revenue": revenue, "profit": profit, "crop_type": crop_type, "tier": tier}

        except (ValueError, KeyError, RuntimeError) as e:
            flash(str(e), "danger")

    return render_template("predictions/index.html",
                           result=result, history=history, crops=CROP_TYPES,
                           current_tier=current_tier, tier_labels=TIER_LABELS)
