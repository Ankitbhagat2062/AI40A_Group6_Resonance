"""Transactional mail via the Resend Python SDK. No SMTP implementation."""

from flask import current_app, render_template
import resend


class PlatformMailer:
    def __init__(self) -> None:
        self._configured = False

    def _ensure(self) -> None:
        key = current_app.config.get("RESEND_API_KEY")
        if not key:
            raise RuntimeError("RESEND_API_KEY is not set.")
        resend.api_key = key
        self._configured = True

    def send_contact_notification(
        self, name: str, email: str, topic: str, message: str
    ) -> dict:
        self._ensure()
        inbox = current_app.config.get("CONTACT_INBOX")
        if not inbox:
            raise RuntimeError("CONTACT_INBOX is not set.")
        html = render_template(
            "email/contact_staff.html",
            name=name,
            email=email,
            topic=topic,
            message=message,
        )
        return resend.Emails.send(
            {
                "from": current_app.config["RESEND_FROM"],
                "to": [inbox],
                "reply_to": email,
                "subject": f"Resonance contact · {topic} · {name}",
                "html": html,
            }
        )

    def send_contact_receipt(self, name: str, email: str) -> dict:
        self._ensure()
        html = render_template("email/contact_receipt.html", name=name)
        return resend.Emails.send(
            {
                "from": current_app.config["RESEND_FROM"],
                "to": [email],
                "subject": "We received your note — Resonance",
                "html": html,
            }
        )


mailer = PlatformMailer()
