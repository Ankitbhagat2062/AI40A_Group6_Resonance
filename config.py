import os
import secrets
from pathlib import Path
from cryptography.fernet import Fernet


BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Centralized configuration for Resonance Flask application."""

    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
    ENCRYPTION_KEY = os.environ.get("RESONANCE_FERNET_KEY") or Fernet.generate_key().decode("utf-8")

    # Database configuration: defaults to MySQL via PyMySQL when MYSQL_HOST is reachable,
    # with automatic SQLite fallback in local preview environments without a MySQL server.
    DB_ENGINE = os.environ.get("DB_ENGINE", "auto").lower()  # auto | mysql | sqlite
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "")
    MYSQL_PORT = int(os.environ.get("MYSQL_PORT", "3306"))
    MYSQL_USER = os.environ.get("MYSQL_USER", "")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_DB = os.environ.get("MYSQL_DB", "")
    SQLITE_PATH = os.environ.get("SQLITE_PATH", str(BASE_DIR / "resonance.db"))

    # CSRF & Session Cookie Settings (compatible with HTTPS iframe previews and localhost)
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = os.environ.get("SESSION_COOKIE_SAMESITE", "Lax")
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"

    # Optional SMTP email delivery for Quiz Report
    SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM = os.environ.get("SMTP_FROM", "")

    # Cloudinary media upload configuration
    CLOUDINARY_CLOUD_NAME = os.environ.get("CLOUDINARY_CLOUD_NAME", "")
    CLOUDINARY_API_KEY = os.environ.get("CLOUDINARY_API_KEY", "")
    CLOUDINARY_API_SECRET = os.environ.get("CLOUDINARY_API_SECRET", "")

    APP_NAME = "Resonance"
    PORT = int(os.environ.get("FLASK_PORT", "5000"))
    DEBUG = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
