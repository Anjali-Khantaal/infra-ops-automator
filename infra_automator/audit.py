import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS events(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT,
    timestamp TEXT,
    source TEXT,
    payload TEXT
);
CREATE TABLE IF NOT EXISTS runs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER,
    node_id TEXT,
    workflow TEXT,
    started_at TEXT,
    finished_at TEXT,
    status TEXT,
    error TEXT,
    idempotency_key TEXT UNIQUE
);
CREATE TABLE IF NOT EXISTS actions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER,
    step_order INTEGER,
    action TEXT,
    started_at TEXT,
    finished_at TEXT,
    status TEXT,
    output TEXT
);
"""

class Audit:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self):
        cur = self.conn.cursor()
        cur.executescript(SCHEMA)
        self.conn.commit()

    def record_event(self, event: Dict[str, Any]) -> int:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO events(event_type, timestamp, source, payload) VALUES (?,?,?,?)",
            (event["type"], event["timestamp"], event["source"], event["payload_json"])
        )
        self.conn.commit()
        return cur.lastrowid

    def start_run(self, event_id: int, node_id: str, workflow: str, idempotency_key: str) -> int:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO runs(event_id, node_id, workflow, started_at, status, idempotency_key) VALUES (?,?,?,?,?,?)",
            (event_id, node_id, workflow, datetime.utcnow().isoformat(), "running", idempotency_key)
        )
        self.conn.commit()
        return cur.lastrowid

    def finish_run(self, run_id: int, status: str, error: Optional[str] = None):
        cur = self.conn.cursor()
        cur.execute(
            "UPDATE runs SET finished_at=?, status=?, error=? WHERE id=?",
            (datetime.utcnow().isoformat(), status, error, run_id)
        )
        self.conn.commit()

    def record_action(self, run_id: int, step_order: int, action: str, status: str, output: str):
        cur = self.conn.cursor()
        now = datetime.utcnow().isoformat()
        cur.execute(
            "INSERT INTO actions(run_id, step_order, action, started_at, finished_at, status, output) VALUES (?,?,?,?,?,?,?)",
            (run_id, step_order, action, now, now, status, output[:2000])
        )
        self.conn.commit()

    def idempotent_exists(self, key: str) -> bool:
        cur = self.conn.cursor()
        cur.execute("SELECT 1 FROM runs WHERE idempotency_key=? AND status='success' LIMIT 1", (key,))
        return cur.fetchone() is not None
