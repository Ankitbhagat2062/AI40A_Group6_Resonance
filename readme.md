# Resonance

Resonance is a Python Flask web application for breed compatibility assessments, dog care records, quizzes, blog management, and platform analytics, backed by MySQL with automatic SQLite fallback and styled with Tailwind CSS.

---

## Prerequisites

- **Python 3.10+** (ensure `python` / `pip` are available in your terminal)
- **Git** (to clone the repository)
- **MySQL** (optional — the application supports `DB_ENGINE="auto"` with SQLite fallback at `resonance.db`)

---

## Step-by-Step Setup & Run Guide

### 1. Clone the Repository

```bash
git clone https://github.com/Ankitbhagat2062/AI40A_Group6_Resonance.git
```

```

cd AI40A_Group6_Resonance
```

### 2. Create and Activate a Virtual Environment

Create the virtual environment in the project root:

```bash
python -m venv venv
```

Activate it using the command for your shell:

- **Windows (CMD)**
  ```cmd
  venv\Scripts\activate
  ```

- **Windows (PowerShell)**
  ```powershell
  venv\Scripts\Activate.ps1
  ```

- **macOS / Linux**
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies

With the virtual environment activated, install all required packages at once:

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables (`.env`)

Create a new file named `.env` in the project root and configure your keys and service settings:

```env
SECRET_KEY=""
ENCRYPTION_KEY=""
DB_ENGINE="auto"
MYSQL_HOST="127.0.0.1"
MYSQL_PORT="3306"
MYSQL_USER="root"
MYSQL_PASSWORD=""
MYSQL_DB="resonance"
SQLITE_PATH="resonance.db"

# CSRF & Session Cookie Settings (compatible with HTTPS iframe previews and localhost)
WTF_CSRF_ENABLED=True
WTF_CSRF_TIME_LIMIT=3600
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE="Lax"
SESSION_COOKIE_SECURE="false"

# SMTP Settings
SMTP_HOST="smtp.gmail.com"
SMTP_PORT="587"
SMTP_USER="yourEmail"
SMTP_PASSWORD="YourAppPassword"
SMTP_FROM="yourEmail"

# Cloudinary media upload configuration
CLOUDINARY_CLOUD_NAME=""
CLOUDINARY_API_KEY=""
CLOUDINARY_API_SECRET=""

APP_NAME="Resonance"
PORT="5000"
DEBUG="true"
```

> Tip: Generate strong values for `SECRET_KEY` and `ENCRYPTION_KEY` before running in shared or production environments.

### 5. Run the Application

Start the Flask server:

```bash
python run.py
```

Once running, open your local app URL on port `5000` (or the port configured in `PORT`) in your browser.