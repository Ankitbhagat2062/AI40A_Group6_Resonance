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


db = Database()