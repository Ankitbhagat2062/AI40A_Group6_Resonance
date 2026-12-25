# models/quiz_result.py

import json
from app.database import db
from app.models.base_model import BaseModel


class QuizResultModel(BaseModel):
    """Persists completed breed matching quiz reports and email dispatch records."""

    table_name = "quiz_results"

    @classmethod
    def latest_for_user(cls, user_id: int):
        row = db.fetch_one(
            "SELECT * FROM quiz_results WHERE user_id = %s ORDER BY id DESC LIMIT 1",
            (user_id,),
        )
        if not row:
            return None
        row["answers"] = json.loads(row["answers_json"])
        row["top_3"] = json.loads(row["top_breeds_json"])
        if row.get("recipient_email"):
            row["recipient_email"] = db.decrypt_text(row["recipient_email"])
        return row

    @classmethod
    def create_attempt(cls, user_id: int, evaluation: dict) -> int:
        return db.execute(
            """
            INSERT INTO quiz_results (user_id, answers_json, top_breeds_json, report_summary, email_sent, email_status)
            VALUES (%s, %s, %s, %s, 0, 'awaiting_email')
            """,
            (
                user_id,
                json.dumps(evaluation["answers"]),
                json.dumps(evaluation["top_3"]),
                evaluation["report_summary"],
            ),
        )

    @classmethod
    def mark_emailed(cls, result_id: int, user_id: int, recipient_name: str, recipient_email: str, sent: bool, status_msg: str):
        encrypted_email = db.encrypt_text(recipient_email.strip().lower())
        db.execute(
            """
            UPDATE quiz_results
            SET recipient_name = %s, recipient_email = %s, email_sent = %s, email_status = %s
            WHERE id = %s AND user_id = %s
            """,
            (recipient_name.strip(), encrypted_email, 1 if sent else 0, status_msg, result_id, user_id),
        )
    @classmethod
    def count_all(cls) -> int:
        row = db.fetch_one("SELECT COUNT(*) AS cnt FROM quiz_results")
        return int(row["cnt"]) if row else 0

    @classmethod
    def all_with_users(cls):
        return db.fetch_all(
            """
            SELECT q.id, q.user_id, COALESCE(u.name, 'User') AS user_name,
                   q.top_breeds_json, q.created_at
            FROM quiz_results q
            LEFT JOIN users u ON u.id = q.user_id
            ORDER BY q.created_at DESC
            """
        ) or []
    
    @classmethod
    def clear_for_user(cls, user_id: int):
        db.execute("DELETE FROM quiz_results WHERE user_id = %s", (user_id,))


class ContactMessageModel(BaseModel):
    """Stores public contact form inquiries."""

    table_name = "contact_messages"

    @classmethod
    def create(cls, name: str, email: str, subject: str, message: str) -> int:
        return db.execute(
            "INSERT INTO contact_messages (name, email, subject, message) VALUES (%s, %s, %s, %s)",
            (name.strip(), email.strip().lower(), subject.strip(), message.strip()),
        )
    
    @classmethod
    def count_all(cls) -> int:
        row = db.fetch_one("SELECT COUNT(*) AS cnt FROM contact_messages")
        return int(row["cnt"]) if row else 0

    @classmethod
    def list_all(cls):
        return db.fetch_all(
            """
            SELECT id, name, email, subject, message, created_at
            FROM contact_messages
            ORDER BY created_at DESC, id DESC
            """
        ) or []