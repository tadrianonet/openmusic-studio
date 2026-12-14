"""Persistent single-worker queue. Transactions arbitrate concurrent claims."""
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path


class Queue:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('PENDING','RUNNING','COMPLETED','FAILED','CANCELLED')),
                created_at TEXT NOT NULL, error TEXT, result TEXT
            );
            CREATE TABLE IF NOT EXISTS job_events (
                id INTEGER PRIMARY KEY, job_id TEXT NOT NULL REFERENCES jobs(id),
                state TEXT NOT NULL, created_at TEXT NOT NULL
            );
            PRAGMA user_version=1;
        """)

    def _event(self, job_id, state):
        self.db.execute("INSERT INTO job_events(job_id,state,created_at) VALUES(?,?,?)",
                        (job_id, state, datetime.now(timezone.utc).isoformat()))

    def enqueue(self, kind, payload):
        job_id = str(uuid.uuid4())
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self.db.execute("INSERT INTO jobs(id,kind,payload,state,created_at) VALUES(?,?,?,'PENDING',?)",
                            (job_id, kind, json.dumps(payload), datetime.now(timezone.utc).isoformat()))
            self._event(job_id, "PENDING")
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        return job_id

    def claim(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            running = self.db.execute("SELECT 1 FROM jobs WHERE state='RUNNING'").fetchone()
            row = None if running else self.db.execute(
                "SELECT * FROM jobs WHERE state='PENDING' ORDER BY created_at,id LIMIT 1").fetchone()
            if row:
                self.db.execute("UPDATE jobs SET state='RUNNING' WHERE id=?", (row["id"],))
                self._event(row["id"], "RUNNING")
            self.db.execute("COMMIT")
            return self.get(row["id"]) if row else None
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def get(self, job_id):
        row = self.db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        return dict(row) if row else None

    def finish(self, job_id, result=None, error=None):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            state = "FAILED" if error is not None else "COMPLETED"
            changed = self.db.execute(
                "UPDATE jobs SET state=?,result=?,error=? WHERE id=? AND state='RUNNING'",
                (state, json.dumps(result), error, job_id)).rowcount
            if changed != 1:
                raise ValueError("Only a running job can finish")
            self._event(job_id, state)
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def recover(self):
        """Call only before workers start: fail interrupted jobs, never silently repeat inference."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            rows = self.db.execute("SELECT id FROM jobs WHERE state='RUNNING'").fetchall()
            for row in rows:
                self.db.execute("UPDATE jobs SET state='FAILED',error='Interrupted by restart' WHERE id=?", (row["id"],))
                self._event(row["id"], "FAILED")
            self.db.execute("COMMIT")
            return len(rows)
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def close(self):
        self.db.close()
