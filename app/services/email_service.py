import smtplib
from email.message import EmailMessage
from flask import current_app


def build_quiz_report_text(recipient_name: str, report: dict) -> str:
    """Format the full breed match report text body for email and preview."""
    lines = [
        f"Hello {recipient_name},",
        "",
        "Thank you for completing the Resonance Breed Compatibility Assessment.",
        "",
        "SUMMARY",
        "-" * 48,
        report.get("report_summary", ""),
        "",
        "TOP 3 RECOMMENDED BREEDS",
        "-" * 48,
    ]
    for idx, breed in enumerate(report.get("top_3", []), start=1):
        lines.extend([
            f"{idx}. {breed['name']} ({breed['score']}% Match)",
            f"   Size: {breed['size']} ({breed['weight_range']}) | Lifespan: {breed['lifespan']}",
            f"   Why it fits: {breed['reason']}",
            f"   Profile: {breed['summary']}",
            f"   Care focus: {breed['care_focus']}",
            "",
        ])

    lines.extend([
        "Warm regards,",
        "Resonance Canine Care Team",
    ])
    return "\n".join(lines)


