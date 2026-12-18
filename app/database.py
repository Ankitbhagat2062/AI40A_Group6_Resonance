import sqlite3
import pymysql
import pymysql.cursors
from collections.abc import Mapping
from contextlib import contextmanager
from typing import Any
from cryptography.fernet import Fernet


class Database:
    """Database connection manager supporting PyMySQL (MySQL) and SQLite fallback."""

    def __init__(self, config: Mapping[str, Any] | None = None):
        self.config: Mapping[str, Any] = {}
        self.backend = "sqlite"
        self.sqlite_path = "resonance.db"
        self._fernet = None
        if config is not None:
            self.configure(config)

    def configure(self, config: Mapping[str, Any]) -> None:
        engine = config.get("DB_ENGINE", "auto")
        if not isinstance(engine, str):
            raise TypeError("DB_ENGINE must be a string")
        engine = engine.lower()
        if engine not in {"auto", "mysql", "sqlite"}:
            raise ValueError(f"Unsupported DB_ENGINE: {engine}")

        self.config = config
        self.backend = (
            "mysql"
            if engine == "mysql" or (engine == "auto" and config.get("MYSQL_HOST"))
            else "sqlite"
        )
        self.sqlite_path = config.get("SQLITE_PATH", self.sqlite_path)

        encryption_key = config.get("ENCRYPTION_KEY")
        if isinstance(encryption_key, str):
            encryption_key = encryption_key.encode("utf-8")
        self._fernet = Fernet(encryption_key) if encryption_key else None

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

    def execute(self, query: str, params=()):
        adapted = self._adapt_query(query)
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute(adapted, params)
            return cur.lastrowid
      
db = Database()