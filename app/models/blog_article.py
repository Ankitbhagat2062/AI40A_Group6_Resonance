# models/blog_article.py
import json
import re
from app.database import db
from app.models.base_model import BaseModel


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "").strip().lower()).strip("-")
    return slug or "new-blog-post"


class BlogArticleModel(BaseModel):
    """Stores admin-created blog articles using the BLOG_ARTICLES schema."""

    table_name = "blog_articles"

    @classmethod
    def ensure_table(cls):
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS blog_articles (
                id VARCHAR(160) PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                subtitle TEXT NOT NULL,
                category VARCHAR(120) NOT NULL,
                author VARCHAR(160) NOT NULL,
                published VARCHAR(80) NOT NULL,
                read_time VARCHAR(40) NOT NULL,
                image VARCHAR(255) NOT NULL,
                image_alt VARCHAR(255) NOT NULL,
                excerpt TEXT NOT NULL,
                pull_quote TEXT NOT NULL,
                sections_json TEXT NOT NULL,
                faqs_json TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    @classmethod
    def create_article(cls, data: dict) -> str:
        cls.ensure_table()
        base_slug = _slugify(data.get("id") or data.get("title", ""))
        article_id = base_slug
        counter = 2
        while db.fetch_one("SELECT id FROM blog_articles WHERE id = %s", (article_id,)):
            article_id = f"{base_slug}-{counter}"
            counter += 1

        db.execute(
            """
            INSERT INTO blog_articles (
                id, title, subtitle, category, author, published, read_time,
                image, image_alt, excerpt, pull_quote, sections_json, faqs_json
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                article_id,
                data["title"].strip(),
                data["subtitle"].strip(),
                data["category"].strip(),
                data["author"].strip(),
                data["published"].strip(),
                data["read_time"].strip(),
                data["image"].strip(),
                data["image_alt"].strip(),
                data["excerpt"].strip(),
                data["pull_quote"].strip(),
                json.dumps(data.get("sections", [])),
                json.dumps(data.get("faqs", [])),
            ),
        )
        return article_id

    @classmethod
    def list_all_dicts(cls) -> list[dict]:
        cls.ensure_table()
        rows = db.fetch_all("SELECT * FROM blog_articles ORDER BY created_at DESC") or []
        articles = []
        for row in rows:
            try:
                sections = json.loads(row.get("sections_json") or "[]")
            except (TypeError, ValueError):
                sections = []
            try:
                faqs = json.loads(row.get("faqs_json") or "[]")
            except (TypeError, ValueError):
                faqs = []
            articles.append(
                {
                    "id": row["id"],
                    "title": row["title"],
                    "subtitle": row["subtitle"],
                    "category": row["category"],
                    "author": row["author"],
                    "published": row["published"],
                    "read_time": row["read_time"],
                    "image": row["image"],
                    "image_alt": row["image_alt"],
                    "excerpt": row["excerpt"],
                    "pull_quote": row["pull_quote"],
                    "sections": sections,
                    "faqs": faqs,
                }
            )
        return articles

    @classmethod
    def get_by_id(cls, article_id: str) -> dict | None:
        cls.ensure_table()
        row = db.fetch_one("SELECT * FROM blog_articles WHERE id = %s", (article_id,))
        if not row:
            return None
        try:
            sections = json.loads(row.get("sections_json") or "[]")
        except (TypeError, ValueError):
            sections = []
        try:
            faqs = json.loads(row.get("faqs_json") or "[]")
        except (TypeError, ValueError):
            faqs = []
        return {
            "id": row["id"],
            "title": row["title"],
            "subtitle": row["subtitle"],
            "category": row["category"],
            "author": row["author"],
            "published": row["published"],
            "read_time": row["read_time"],
            "image": row["image"],
            "image_alt": row["image_alt"],
            "excerpt": row["excerpt"],
            "pull_quote": row["pull_quote"],
            "sections": sections,
            "faqs": faqs,
        }

    @classmethod
    def update_article(cls, article_id: str, data: dict) -> None:
        cls.ensure_table()
        db.execute(
            """
            UPDATE blog_articles
            SET title = %s,
                subtitle = %s,
                category = %s,
                author = %s,
                published = %s,
                read_time = %s,
                image = %s,
                image_alt = %s,
                excerpt = %s,
                pull_quote = %s,
                sections_json = %s,
                faqs_json = %s
            WHERE id = %s
            """,
            (
                data["title"].strip(),
                data["subtitle"].strip(),
                data["category"].strip(),
                data["author"].strip(),
                data["published"].strip(),
                data["read_time"].strip(),
                data["image"].strip(),
                data["image_alt"].strip(),
                data["excerpt"].strip(),
                data["pull_quote"].strip(),
                json.dumps(data.get("sections", [])),
                json.dumps(data.get("faqs", [])),
                article_id,
            ),
        )

    @classmethod
    def delete_article(cls, article_id: str) -> None:
        cls.ensure_table()
        db.execute("DELETE FROM blog_articles WHERE id = %s", (article_id,))

    @classmethod
    def delete_articles(cls, article_ids: list[str]) -> int:
        cls.ensure_table()
        cleaned = [str(aid).strip() for aid in article_ids if str(aid).strip()]
        if not cleaned:
            return 0
        placeholders = ", ".join(["%s"] * len(cleaned))
        db.execute(f"DELETE FROM blog_articles WHERE id IN ({placeholders})", tuple(cleaned))
        return len(cleaned)



        