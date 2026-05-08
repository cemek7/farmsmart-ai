# FarmSmart AI

A web-based farm finance tracker with AI-powered revenue prediction, built for Nigerian smallholder crop farmers.

## Features

- **Expense Tracking** — Log seed, fertilizer, labor, irrigation, transport, and other costs per crop season
- **Income Tracking** — Record harvest sales with quantity and optional expense-season linking
- **Profit/Loss Reports** — Time-filtered financial summaries with crop-level breakdowns
- **AI Revenue Prediction** — 3-tier machine learning model predicts expected revenue from planned costs
- **Dashboard** — KPI cards, monthly bar chart (expenses vs income), and prediction history

## AI Model Tiers

| Tier | Requires | Description |
|------|----------|-------------|
| Personal | ≥ 5 paired records | Trained on your own harvest history |
| Community | ≥ 5 users with pairs | Trained on all farmers' paired records |
| Baseline | Always available | Seeded from Nigerian FAOSTAT/NAERLS crop yield statistics |

Link a harvest (income) to an expense season when recording income to build training pairs and unlock a personalised model.

## Stack

- **Backend**: Python 3.11 · Flask 3.x · SQLAlchemy 2.x
- **Database**: MySQL (production) · SQLite (tests)
- **ML**: scikit-learn RandomForestRegressor · joblib
- **Frontend**: Bootstrap 5 · Chart.js 4

## Project Structure

```
farmsmart-ai/
├── app/
│   ├── models/          # SQLAlchemy ORM models
│   ├── routes/          # Blueprint route handlers
│   ├── templates/       # Jinja2 HTML templates
│   ├── ml/              # ML training + prediction
│   │   └── models/      # Saved .joblib model files
│   ├── extensions.py    # db, login_manager, csrf
│   └── config.py        # Dev / Test / Prod configs
├── migrations/
│   └── init.sql         # Raw SQL schema
├── tests/               # pytest test suite (33 tests)
├── run.py               # Development entry point
├── setup.py             # One-time DB init + baseline model training
├── requirements.txt
└── .env.example
```

## Setup

### 1. Clone and create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set DATABASE_URL and SECRET_KEY
```

### 3. Initialise database and train baseline model

```bash
python setup.py
```

This creates all tables and trains the baseline ML model from Nigerian crop yield data.

### 4. Run

```bash
python run.py
```

Visit `http://127.0.0.1:5000`

## Running Tests

```bash
pytest tests/ -v
```

Tests use SQLite in-memory — no MySQL required.

## Supported Crops

Maize · Rice · Cassava · Yam · Tomato

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_ENV` | `development` / `testing` / `production` | `development` |
| `DATABASE_URL` | SQLAlchemy connection string | SQLite (dev) |
| `SECRET_KEY` | Flask session signing key | required |

## Academic Context

Built as the implementation component of a final-year project on AI-assisted farm financial management for Nigerian smallholder farmers. The three-tier model design ensures predictions remain useful at every stage — even before the farmer has enough personal data for a custom model.
