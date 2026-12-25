# models/user_record.py

from app.database import db
from app.models.base_model import BaseModel


class DogRecordModel(BaseModel):
    """Stores a user's dog companion profiles and care measurements."""

    table_name = "dog_records"

    @classmethod
    def list_for_user(cls, user_id: int):
        return db.fetch_all(
            "SELECT * FROM dog_records WHERE user_id = %s ORDER BY created_at DESC, id DESC",
            (user_id,),
        )

    @classmethod
    def create(cls, user_id: int, dog_name: str, breed: str, age_months: int, weight_lbs: float, notes: str = "") -> int:
        return db.execute(
            "INSERT INTO dog_records (user_id, dog_name, breed, age_months, weight_lbs, notes) VALUES (%s, %s, %s, %s, %s, %s)",
            (user_id, dog_name.strip(), breed.strip(), int(age_months), float(weight_lbs), notes.strip()),
        )

    @classmethod
    def update_owned(cls, record_id: int, user_id: int, dog_name: str, breed: str, age_months: int, weight_lbs: float, notes: str = ""):
        db.execute(
            """
            UPDATE dog_records
            SET dog_name = %s, breed = %s, age_months = %s, weight_lbs = %s, notes = %s
            WHERE id = %s AND user_id = %s
            """,
            (dog_name.strip(), breed.strip(), int(age_months), float(weight_lbs), notes.strip(), record_id, user_id),
        )

    @classmethod
    def delete_owned(cls, record_id: int, user_id: int):
        db.execute("DELETE FROM dog_records WHERE id = %s AND user_id = %s", (record_id, user_id))

    @classmethod
    def count_all(cls) -> int:
        row = db.fetch_one("SELECT COUNT(*) AS cnt FROM dog_records")
        return int(row["cnt"]) if row else 0
    