# models/user.py

from werkzeug.security import generate_password_hash, check_password_hash
from app.database import db
from app.models.base_model import BaseModel


class UserModel(BaseModel):
    """User account model supporting registration, authentication, updates, and deletion."""

    table_name = "users"

    @classmethod
    def find_by_email(cls, email: str):
        return db.fetch_one("SELECT * FROM users WHERE email = %s", (email.strip().lower(),))

    @classmethod
    def create(cls, name: str, email: str, password: str, role: str = "user") -> int:
        pw_hash = generate_password_hash(password)
        return db.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
            (name.strip(), email.strip().lower(), pw_hash, role),
        )

    @classmethod
    def authenticate(cls, email: str, password: str):
        user = cls.find_by_email(email)
        if not user:
            return None
        if check_password_hash(user["password_hash"], password):
            return user
        return None

    @classmethod
    def update_profile(cls, user_id: int, name: str, email: str, bio: str = "", favorite_breed: str = ""):
        db.execute(
            "UPDATE users SET name = %s, email = %s, bio = %s, favorite_breed = %s WHERE id = %s",
            (name.strip(), email.strip().lower(), bio.strip(), favorite_breed.strip(), user_id),
        )

    @classmethod
    def list_all(cls):
        return db.fetch_all("SELECT id, name, email, role, bio, favorite_breed, created_at FROM users ORDER BY created_at DESC")
    
    @classmethod
    def count_all(cls) -> int:
        row = db.fetch_one("SELECT COUNT(*) AS cnt FROM users")
        return int(row["cnt"]) if row else 0
    @classmethod
    def update_role(cls, user_id: int, role: str):
        safe_role = "admin" if role == "admin" else "user"
        db.execute("UPDATE users SET role = %s WHERE id = %s", (safe_role, user_id))
