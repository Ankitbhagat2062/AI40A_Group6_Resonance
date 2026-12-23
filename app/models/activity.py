# models/activity.py
import json
from app.database import db
from app.models.base_model import BaseModel
from app.services.calculators import CALCULATOR_MAP, CALCULATOR_CATALOG
from app.services.blog_data import get_all_blog_articles, get_blog_map

class ActivityModel(BaseModel):
    """Tracks calculator usage, blog article reads, and personalized best features."""

    table_name = "activity_logs"

    @classmethod
    def record(cls, user_id, activity_type: str, item_key: str, item_label: str, metadata: dict | None = None):
        db.execute(
            "INSERT INTO activity_logs (user_id, activity_type, item_key, item_label, metadata_json) VALUES (%s, %s, %s, %s, %s)",
            (user_id, activity_type, item_key, item_label, json.dumps(metadata or {})),
        )

    @classmethod
    def top_calculators_global(cls, limit: int = 4):
        rows = db.fetch_all(
            """
            SELECT item_key, COUNT(*) AS uses
            FROM activity_logs
            WHERE activity_type = 'calculator'
            GROUP BY item_key
            ORDER BY uses DESC
            LIMIT %s
            """,
            (limit,),
        )
        results = []
        seen = set()
        for row in rows:
            calc = CALCULATOR_MAP.get(row["item_key"])
            if calc:
                results.append({**calc, "uses": int(row["uses"])})
                seen.add(row["item_key"])
        for calc in CALCULATOR_CATALOG:
            if len(results) >= limit:
                break
            if calc["slug"] not in seen:
                results.append({**calc, "uses": 1})
        return results

