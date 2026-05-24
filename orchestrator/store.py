import sqlite3
import json
import os
from datetime import datetime
from .models import Task, TaskResult


class TaskStore:
    """SQLite-backed task history and metrics store."""

    def __init__(self, db_path: str = "./data/orchestrator.db"):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                description TEXT NOT NULL,
                context TEXT,
                status TEXT DEFAULT 'pending',
                total_tokens INTEGER DEFAULT 0,
                sub_tasks TEXT,
                created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS results (
                task_id TEXT PRIMARY KEY,
                summary TEXT,
                artifacts TEXT,
                total_tokens INTEGER,
                execution_time REAL,
                success BOOLEAN,
                created_at TEXT,
                FOREIGN KEY (task_id) REFERENCES tasks(id)
            );
            CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
            CREATE INDEX IF NOT EXISTS idx_tasks_created ON tasks(created_at);
        """)
        self.conn.commit()

    def save_task(self, task: Task):
        self.conn.execute(
            """INSERT OR REPLACE INTO tasks (id, description, context, status, total_tokens, sub_tasks, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                task.id,
                task.description,
                json.dumps(task.context),
                task.status.value,
                task.total_tokens,
                json.dumps([st.model_dump() for st in task.sub_tasks], default=str),
                task.created_at.isoformat(),
            ),
        )
        self.conn.commit()

    def save_result(self, result: TaskResult):
        self.conn.execute(
            """INSERT OR REPLACE INTO results (task_id, summary, artifacts, total_tokens, execution_time, success, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                result.task_id,
                result.summary,
                json.dumps(result.artifacts),
                result.total_tokens,
                result.execution_time_seconds,
                result.success,
                datetime.utcnow().isoformat(),
            ),
        )
        self.conn.commit()

    def get_stats(self) -> dict:
        row = self.conn.execute(
            "SELECT COUNT(*) as total, SUM(total_tokens) as tokens, AVG(execution_time) as avg_time FROM results"
        ).fetchone()
        return {
            "total_tasks": row["total"] or 0,
            "total_tokens": row["tokens"] or 0,
            "avg_execution_time": round(row["avg_time"] or 0, 2),
        }

    def close(self):
        self.conn.close()
