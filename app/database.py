import sqlite3
import pymysql
import pymysql.cursors
from contextlib import contextmanager
from cryptography.fernet import Fernet
from werkzeug.security import generate_password_hash


class Database:
    """Database connection manager supporting PyMySQL (MySQL) and SQLite fallback."""

    def __init__(self, config=None):
        self.config = config
        self.backend = "sqlite"
        self.sqlite_path = "resonance.db"
        self._fernet = None
        if config is not None:
            self.configure(config)

    def configure(self, config):
        self.config = config
        self.sqlite_path = config.get("SQLITE_PATH", "resonance.db")
        key = config.get("ENCRYPTION_KEY")
        if isinstance(key, str):
            key = key.encode("utf-8")
        self._fernet = Fernet(key) if key else None

        engine = config.get("DB_ENGINE", "auto")
        if engine == "sqlite":
            self.backend = "sqlite"
            return

        if engine in ("mysql", "auto"):
            try:
                conn = pymysql.connect(
                    host=config.get("MYSQL_HOST", "127.0.0.1"),
                    port=int(config.get("MYSQL_PORT", 3306)),
                    user=config.get("MYSQL_USER", "root"),
                    password=config.get("MYSQL_PASSWORD", ""),
                    database=config.get("MYSQL_DB", "resonance"),
                    connect_timeout=1,
                    cursorclass=pymysql.cursors.DictCursor,
                )
                conn.close()
                self.backend = "mysql"
            except Exception:
                if engine == "mysql":
                    raise
                self.backend = "sqlite"

    def encrypt_text(self, value: str) -> str:
        if not value or not self._fernet:
            return value
        return self._fernet.encrypt(value.encode("utf-8")).decode("utf-8")

    def decrypt_text(self, token: str) -> str:
        if not token or not self._fernet:
            return token
        try:
            return self._fernet.decrypt(token.encode("utf-8")).decode("utf-8")
        except Exception:
            return token

    @contextmanager
    def get_connection(self):
        if self.backend == "mysql":
            conn = pymysql.connect(
                host=self.config.get("MYSQL_HOST", "127.0.0.1"),
                port=int(self.config.get("MYSQL_PORT", 3306)),
                user=self.config.get("MYSQL_USER", "root"),
                password=self.config.get("MYSQL_PASSWORD", ""),
                database=self.config.get("MYSQL_DB", "resonance"),
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=False,
            )
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
        else:
            conn = sqlite3.connect(self.sqlite_path)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def _adapt_query(self, query: str) -> str:
        if self.backend == "sqlite":
            return query.replace("%s", "?")
        return query

    def fetch_one(self, query: str, params=()):
        adapted = self._adapt_query(query)
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute(adapted, params)
            row = cur.fetchone()
            if row is None:
                return None
            return dict(row)

    def fetch_all(self, query: str, params=()):
        adapted = self._adapt_query(query)
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute(adapted, params)
            rows = cur.fetchall()
            return [dict(r) for r in rows]

    def execute(self, query: str, params=()):
        adapted = self._adapt_query(query)
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute(adapted, params)
            return cur.lastrowid

    def init_schema(self):
        """Initialize database tables and seed baseline editorial/demo data."""
        if self.backend == "mysql":
            id_col = "INT AUTO_INCREMENT PRIMARY KEY"
            ts_default = "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
        else:
            id_col = "INTEGER PRIMARY KEY AUTOINCREMENT"
            ts_default = "DATETIME DEFAULT CURRENT_TIMESTAMP"

        statements = [
            f"""
            CREATE TABLE IF NOT EXISTS users (
                id {id_col},
                name VARCHAR(120) NOT NULL,
                email VARCHAR(190) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(32) NOT NULL DEFAULT 'user',
                bio TEXT DEFAULT '',
                favorite_breed VARCHAR(120) DEFAULT '',
                created_at {ts_default}
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS dog_records (
                id {id_col},
                user_id INTEGER NOT NULL,
                dog_name VARCHAR(120) NOT NULL,
                breed VARCHAR(120) NOT NULL DEFAULT '',
                age_months INTEGER NOT NULL DEFAULT 12,
                weight_lbs REAL NOT NULL DEFAULT 30.0,
                notes TEXT DEFAULT '',
                created_at {ts_default},
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id {id_col},
                user_id INTEGER,
                activity_type VARCHAR(32) NOT NULL,
                item_key VARCHAR(120) NOT NULL,
                item_label VARCHAR(180) NOT NULL,
                metadata_json TEXT DEFAULT '{{}}',
                created_at {ts_default},
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS quiz_results (
                id {id_col},
                user_id INTEGER NOT NULL,
                recipient_name VARCHAR(120) DEFAULT '',
                recipient_email VARCHAR(190) DEFAULT '',
                answers_json TEXT NOT NULL,
                top_breeds_json TEXT NOT NULL,
                report_summary TEXT DEFAULT '',
                email_sent INTEGER NOT NULL DEFAULT 0,
                email_status VARCHAR(120) DEFAULT 'pending',
                created_at {ts_default},
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS contact_messages (
                id {id_col},
                name VARCHAR(120) NOT NULL,
                email VARCHAR(190) NOT NULL,
                subject VARCHAR(180) NOT NULL,
                message TEXT NOT NULL,
                created_at {ts_default}
            )
            """,
        ]

        with self.get_connection() as conn:
            cur = conn.cursor()
            for stmt in statements:
                cur.execute(stmt)

        self._seed_initial_data()

    def _seed_initial_data(self):
        """Seed deterministic demo/admin accounts and baseline popularity metrics."""
        existing_demo = self.fetch_one("SELECT id FROM users WHERE email = %s", ("demo@resonance.pet",))
        if not existing_demo:
            demo_hash = generate_password_hash("Resonance2026!")
            demo_id = self.execute(
                "INSERT INTO users (name, email, password_hash, role, bio, favorite_breed) VALUES (%s, %s, %s, %s, %s, %s)",
                (
                    "Clara Vance",
                    "demo@resonance.pet",
                    demo_hash,
                    "user",
                    "Caregiver to a two-year-old Golden Retriever in Portland.",
                    "Golden Retriever",
                ),
            )
            self.execute(
                "INSERT INTO dog_records (user_id, dog_name, breed, age_months, weight_lbs, notes) VALUES (%s, %s, %s, %s, %s, %s)",
                (demo_id, "Bramble", "Golden Retriever", 26, 64.5, "Active trail companion, salmon & oat diet."),
            )

        existing_admin = self.fetch_one("SELECT id FROM users WHERE email = %s", ("admin@resonance.pet",))
        if not existing_admin:
            admin_hash = generate_password_hash("AdminResonance2026!")
            self.execute(
                "INSERT INTO users (name, email, password_hash, role, bio, favorite_breed) VALUES (%s, %s, %s, %s, %s, %s)",
                (
                    "Resonance Editorial",
                    "admin@resonance.pet",
                    admin_hash,
                    "admin",
                    "Curatorial & veterinary data stewardship team.",
                    "Australian Shepherd",
                ),
            )

        # Baseline global analytics only if table is completely empty
        count_row = self.fetch_one("SELECT COUNT(*) AS cnt FROM activity_logs")
        if count_row and count_row["cnt"] == 0:
            seed_events = [
                ("calculator", "dogage", "Dog Age Calculator", 4),
                ("calculator", "dogfood", "Dog Food Calculator", 3),
                ("calculator", "puppyweight", "Puppy Weight Predictor", 3),
                ("calculator", "doggrowth", "Dog Growth Tracker", 2),
                ("calculator", "dogpregnancy", "Dog Pregnancy Calculator", 2),
                ("calculator", "dogname", "Dog Name Generator", 2),
                ("blog", "canine-longevity-epigenetics", "Beyond the 7-Year Myth: How Canine Longevity Actually Scales", 5),
                ("blog", "precision-fresh-nutrition", "Caloric Density & Fresh Rations for Working and Companion Dogs", 4),
                ("blog", "puppy-growth-plates", "Protecting Growth Plates During Your Puppy's Rapid First Year", 3),
                ("blog", "senior-mobility-care", "Quiet Strength: Nutritional and Joint Stewardship for Senior Dogs", 2),
            ]
            for act_type, key, label, repeats in seed_events:
                for _ in range(repeats):
                    self.execute(
                        "INSERT INTO activity_logs (user_id, activity_type, item_key, item_label) VALUES (%s, %s, %s, %s)",
                        (None, act_type, key, label),
                    )


db = Database()