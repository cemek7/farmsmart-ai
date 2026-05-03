from ..extensions import db
from datetime import datetime, timezone

class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    crop_type = db.Column(db.String(50), nullable=False)
    seed_cost = db.Column(db.Float, default=0.0)
    fertilizer_cost = db.Column(db.Float, default=0.0)
    labor_cost = db.Column(db.Float, default=0.0)
    irrigation_cost = db.Column(db.Float, default=0.0)
    transport_cost = db.Column(db.Float, default=0.0)
    farm_size = db.Column(db.Float, nullable=False)
    predicted_revenue = db.Column(db.Float, nullable=False)
    predicted_profit = db.Column(db.Float, nullable=False)
    model_tier = db.Column(db.String(20), nullable=False)  # "personal" | "community" | "baseline"
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
