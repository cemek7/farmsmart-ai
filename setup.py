"""
Run once after cloning to create DB tables and train the baseline model:
    python setup.py
"""
from dotenv import load_dotenv
load_dotenv()

print("Creating database tables...")
from app import create_app
from app.extensions import db

app = create_app()
with app.app_context():
    db.create_all()
print("Tables created.")

print("Training baseline model...")
import subprocess, sys
subprocess.run([sys.executable, "app/ml/train_baseline.py"], check=True)
print("\nSetup complete. Start the app with: python run.py")
