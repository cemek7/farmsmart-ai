from ..extensions import db
from datetime import datetime, timezone

class Expense(db.Model):
    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    crop_type = db.Column(db.String(50), nullable=False)
    seed_cost = db.Column(db.Float, default=0.0)
    fertilizer_cost = db.Column(db.Float, default=0.0)
    labor_cost = db.Column(db.Float, default=0.0)
    irrigation_cost = db.Column(db.Float, default=0.0)
    transport_cost = db.Column(db.Float, default=0.0)
    other_cost = db.Column(db.Float, default=0.0)
    farm_size = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # back-reference: income records that used this expense as their training pair
    harvests = db.relationship("Income", backref="linked_expense", lazy=True)

    @property
    def total(self) -> float:
        return (
            self.seed_cost + self.fertilizer_cost + self.labor_cost
            + self.irrigation_cost + self.transport_cost + self.other_cost
        )
