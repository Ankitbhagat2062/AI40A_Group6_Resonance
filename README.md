# Resonance

Data-driven **Canine Health Analytics** as a monolithic Flask app. The browser receives finished HTML from Jinja2. There is no React, Vue, Angular, Svelte, or Next.js.

## Stack

| Layer | Choice |
| --- | --- |
| Server | Python 3.12+ · Flask 3.x |
| Views | Jinja2 SSR + Tailwind CSS 3.4 (CDN, utility classes only) |
| Database | MySQL 8.x via Flask-SQLAlchemy (DAO / ORM — no raw SQL) |
| Math | SciPy + encapsulated classes in `resonance/calculations.py` |
| Auth | Clerk (`clerk-backend-api`). There is no maintained `flask-clerk` package; this is the official Clerk Python SDK used the way Clerk documents for Flask. |
| Email | Resend Python SDK |
| Production WSGI | **Waitress** on Windows, **Gunicorn** on Linux. `python run.py` is development-only (Werkzeug). |

## Project map

```
resonance/          # Python package
  calculations.py   # Inheritance + encapsulation (RER/MER, epigenetic age, growth)
  models.py         # User 1:N Pet 1:N WeightRecord with cascade delete
  routes.py         # All HTTP views
  auth.py           # Clerk session verification
  email_service.py  # Resend
  charting.py       # SVG charts built on the server
templates/          # Jinja2
static/js/app.js    # Clerk load + mobile nav (no SPA framework)
```

## Local setup

1. Python 3.12+, MySQL 8 (or `docker compose up -d` for a local MySQL 8.4 with database `resonance`, user `root`, password `password`).
2. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

3. Fill `.env`:
   - **Clerk** — [dashboard](https://dashboard.clerk.com) → API keys. Add `http://127.0.0.1:5000` and `http://localhost:5000` under allowed origins / authorized parties. Enable the Account Portal components Clerk mounts on `/sign-in` and `/sign-up`.
   - **Resend** — API key. Until a domain is verified, `RESEND_FROM` can stay `Resonance <onboarding@resend.dev>`. Set `CONTACT_INBOX` to an address you can read.
   - **MySQL** — `CREATE DATABASE resonance CHARACTER SET utf8mb4;` if you are not using Compose. Tables are created by SQLAlchemy `create_all()` on boot.

4. Development server (Werkzeug, not for production):

```powershell
python run.py
```

Open `http://127.0.0.1:5000`.

5. Production-style WSGI on Windows:

```powershell
python -m waitress --listen=127.0.0.1:8000 wsgi:app
```

On Linux:

```bash
gunicorn -w 3 -b 127.0.0.1:8000 wsgi:app
```

## What the product does

- Guardian accounts via **Clerk** (social login / MFA as configured in Clerk — never local password hashing).
- Pet roster and weight ledger. Deleting a pet cascade-deletes weigh-ins.
- Per-dog analytics: RER/MER, epigenetic human-equivalent age, logistic vs Gompertz growth fit, server-rendered SVG chart.
- Contact form stored in MySQL and mailed with **Resend**.

## OOP engines (grading surface)

- `HealthMetricEngine` — encapsulated mass, shared RER.
- `CaloricMapper(HealthMetricEngine)` — MER factors.
- `EpigeneticAgeModel(HealthMetricEngine)` — `16 * ln(age) + 31`.
- `GrowthCurveModel` → `LogisticGrowthModel`, `GompertzGrowthModel` — SciPy `curve_fit`.
- `CanineAnalyticsFacade` — picks the better curve; routes stay math-free.

This is not a diagnostic veterinary device. Figures are educational implementations of published formulas.

