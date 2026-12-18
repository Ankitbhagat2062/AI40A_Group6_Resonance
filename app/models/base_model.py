
from abc import ABC
from app.database import db


class BaseModel(ABC):
    """Abstract base model providing shared parameterized database helpers."""

    table_name: str = ""

    @classmethod
    def find_by_id(cls, record_id: int):
        return db.fetch_one(f"SELECT * FROM {cls.table_name} WHERE id = %s", (record_id,))

    @classmethod
    def delete_by_id(cls, record_id: int):
        return db.execute(f"DELETE FROM {cls.table_name} WHERE id = %s", (record_id,))

    @classmethod
    def count_all(cls) -> int:
        row = db.fetch_one(f"SELECT COUNT(*) AS cnt FROM {cls.table_name}")
        return int(row["cnt"]) if row else 0