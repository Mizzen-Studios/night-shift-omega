"""Immutable SQLite evidence ledger generated with Tirion and hardened locally."""
import json
import sqlite3


class Ledger:
    def __init__(self, path):
        self.conn = sqlite3.connect(path)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=FULL")
        self.conn.execute("CREATE TABLE IF NOT EXISTS evidence (key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL)")
        self.conn.commit()

    def get(self, key):
        cursor = self.conn.execute("SELECT value FROM evidence WHERE key = ?", (key,))
        row = cursor.fetchone()
        if row:
            return json.loads(row[0])
        return None

    def put(self, key, value):
        json_value = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
        with self.conn:
            self.conn.execute(
                "INSERT OR IGNORE INTO evidence (key, value) VALUES (?, ?)", (key, json_value)
            )
            result = self.conn.execute(
                "SELECT value FROM evidence WHERE key = ?", (key,)
            ).fetchone()
            if result != (json_value,):
                raise ValueError(f"Conflicting checkpoint: {key}")

    def items(self):
        cursor = self.conn.execute("SELECT key, value FROM evidence ORDER BY key")
        return [(key, json.loads(value)) for key, value in cursor]
