from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from ..extensions import db, login_manager
from datetime import datetime, timezone

class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False, default="")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    expenses = db.relationship("Expense", backref="owner", lazy=True,
                               cascade="all, delete-orphan", passive_deletes=True)
    incomes = db.relationship("Income", backref="owner", lazy=True,
                              cascade="all, delete-orphan", passive_deletes=True)
    predictions = db.relationship("Prediction", backref="owner", lazy=True,
                                  cascade="all, delete-orphan", passive_deletes=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"<User {self.email}>"

@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))
