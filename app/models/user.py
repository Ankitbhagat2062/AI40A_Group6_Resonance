# models/user.py

from werkzeug.security import generate_password_hash, check_password_hash
from app.database import db
from app.models.base_model import BaseModel


class UserModel(BaseModel):
    """User account model supporting registration, authentication, updates, and deletion."""

    table_name = "users"
    @classmethod
    def find_by_id(cls, user_id: int):
        return db.fetch_one("SELECT * FROM users WHERE id = %s", (int(user_id),))

    