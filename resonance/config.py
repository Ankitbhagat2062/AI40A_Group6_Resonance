import os

from dotenv import load_dotenv

load_dotenv()


def _csv(name: str, default: str = "") -> list[str]:
    raw = os.environ.get(name, default)
    return [part.strip() for part in raw.split(",") if part.strip()]


class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URI",
        "mysql+mysqlconnector://root:password@127.0.0.1:3306/resonance",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280}

    CLERK_SECRET_KEY = os.environ.get("CLERK_SECRET_KEY", "")
    CLERK_PUBLISHABLE_KEY = os.environ.get("CLERK_PUBLISHABLE_KEY", "")
    CLERK_JWT_KEY = os.environ.get("CLERK_JWT_KEY") or None
    CLERK_AUTHORIZED_PARTIES = _csv(
        "CLERK_AUTHORIZED_PARTIES",
        "http://127.0.0.1:5000,http://localhost:5000",
    )

    RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
    RESEND_FROM = os.environ.get("RESEND_FROM", "Resonance <onboarding@resend.dev>")
    CONTACT_INBOX = os.environ.get("CONTACT_INBOX", "")
