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

    @classmethod
    def top_blogs_global(cls, limit: int = 3):
        rows = db.fetch_all(
            """
            SELECT item_key, COUNT(*) AS reads
            FROM activity_logs
            WHERE activity_type = 'blog'
            GROUP BY item_key
            ORDER BY reads DESC
            LIMIT %s
            """,
            (limit,),
        )
        results = []
        seen = set()
        blog_map = get_blog_map()
        all_articles = get_all_blog_articles()
        for row in rows:
            art = blog_map.get(row["item_key"])
            if art:
                results.append({**art, "reads": int(row["reads"])})
                seen.add(row["item_key"])
        for art in all_articles:
            if len(results) >= limit:
                break
            if art["id"] not in seen:
                results.append({**art, "reads": 1})
        return results

    @classmethod
    def user_analytics(cls, user_id: int) -> dict:
        calc_rows = db.fetch_all(
            """
            SELECT item_key, item_label, COUNT(*) AS count, MAX(created_at) AS last_used
            FROM activity_logs
            WHERE user_id = %s AND activity_type = 'calculator'
            GROUP BY item_key, item_label
            ORDER BY count DESC
            """,
            (user_id,),
        )
        blog_rows = db.fetch_all(
            """
            SELECT item_key, item_label, COUNT(*) AS count, MAX(created_at) AS last_read
            FROM activity_logs
            WHERE user_id = %s AND activity_type = 'blog'
            GROUP BY item_key, item_label
            ORDER BY count DESC
            """,
            (user_id,),
        )
        quiz_count_row = db.fetch_one(
            "SELECT COUNT(*) AS cnt FROM quiz_results WHERE user_id = %s",
            (user_id,),
        )
        quiz_count = int(quiz_count_row["cnt"]) if quiz_count_row else 0

        # Derive personalized "Best Features for You" from real usage patterns
        best_features = []
        if calc_rows:
            top_calc = calc_rows[0]
            best_features.append({
                "title": f"Frequent Tool: {top_calc['item_label']}",
                "detail": f"Used {top_calc['count']} time(s) to track canine health metrics.",
                "url": f"/calculator/{top_calc['item_key']}",
            })
        else:
            best_features.append({
                "title": "Dog Age & Nutrition Calculators",
                "detail": "Measure biological age and daily caloric rations tailored to your dog.",
                "url": "/calculators",
            })

        if blog_rows:
            top_blog = blog_rows[0]
            best_features.append({
                "title": f"Favorite Reading: {top_blog['item_label']}",
                "detail": f"Opened {top_blog['count']} time(s) in your Resonance journal.",
                "url": f"/blog/{top_blog['item_key']}",
            })
        else:
            best_features.append({
                "title": "Veterinary Care Journal",
                "detail": "Evidence-backed articles on longevity, fresh diets, and puppy joints.",
                "url": "/blog",
            })

        if quiz_count > 0:
            best_features.append({
                "title": "Breed Match Report",
                "detail": "Your saved top-3 breed compatibility profile is ready to review or update.",
                "url": "/quiz/result",
            })
        else:
            best_features.append({
                "title": "8-Dimension Breed Matching Quiz",
                "detail": "Find breeds matched to your home size, climate, and daily schedule.",
                "url": "/quiz",
            })

        return {
            "top_calculators": calc_rows,
            "top_blogs": blog_rows,
            "best_features": best_features,
            "total_calculator_runs": sum(int(r["count"]) for r in calc_rows),
            "total_blog_reads": sum(int(r["count"]) for r in blog_rows),
            "quiz_completions": quiz_count,
        }

    @classmethod
    def count_all(cls) -> int:
        row = db.fetch_one("SELECT COUNT(*) AS cnt FROM activity_logs")
        return int(row["cnt"]) if row else 0

    @classmethod
    def recent_with_users(cls, limit: int = 8):
        return db.fetch_all(
            """
            SELECT al.id, al.activity_type, al.item_key, al.item_label, al.created_at,
                   COALESCE(u.name, 'Guest') AS user_name
            FROM activity_logs al
            LEFT JOIN users u ON u.id = al.user_id
            ORDER BY al.created_at DESC, al.id DESC
            LIMIT %s
            """,
            (limit,),
        ) or []

    @classmethod
    def all_for_analytics(cls):
        return db.fetch_all(
            """
            SELECT user_id, activity_type, item_key, item_label, metadata_json, created_at
            FROM activity_logs
            ORDER BY created_at DESC
            """
        ) or []
    @classmethod
    def clear_for_user(cls, user_id: int):
        db.execute("DELETE FROM activity_logs WHERE user_id = %s", (user_id,))