"""
database.py
-----------
SQLite Database Manager & Demo Data Seeder.
Author: Ankita (Enrollment No: S26CSEU2339)
Team: Smart Attendance Predictor - B.Tech CSE (1st Year)

Handles persistent storage using Python's built-in `sqlite3` module:
- `subjects` table: stores course code, subject name, attended and total classes.
- `attendance_logs` table: tracks Present/Absent history for transparency and undo.
- `settings` table: stores the required target attendance percentage (default 75%).
"""

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Dict, Iterator, List, Optional


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "attendance.db")

DEMO_SUBJECTS = [
    ("CSE101", "Python Programming", 28, 32),          # 87.50% - SAFE
    ("MAT102", "Engineering Mathematics I", 24, 30),   # 80.00% - SAFE
    ("CSE103", "Digital Logic Design", 19, 25),        # 76.00% - BORDERLINE
    ("PHY104", "Engineering Physics", 16, 24),         # 66.67% - SHORTAGE
    ("CSE105", "Data Structures Basics", 21, 28),      # 75.00% - BORDERLINE
    ("HUM106", "Communication Skills", 18, 20),        # 90.00% - SAFE
]


class AttendanceDB:
    """Lightweight SQLite wrapper for managing subjects, logs, and settings."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self._init_schema()
        self._seed_if_empty()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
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

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS subjects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT NOT NULL,
                    name TEXT NOT NULL,
                    attended INTEGER NOT NULL DEFAULT 0,
                    total INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS attendance_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject_id INTEGER NOT NULL,
                    subject_name TEXT NOT NULL,
                    action TEXT NOT NULL,
                    prev_attended INTEGER NOT NULL,
                    prev_total INTEGER NOT NULL,
                    new_attended INTEGER NOT NULL,
                    new_total INTEGER NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                """
            )
            conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES ('target_percentage', '75')"
            )

    def _seed_if_empty(self) -> None:
        with self._connect() as conn:
            count = conn.execute("SELECT COUNT(*) FROM subjects").fetchone()[0]
            if count == 0:
                self._insert_demo_subjects(conn)

    def _insert_demo_subjects(self, conn: sqlite3.Connection) -> None:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for code, name, attended, total in DEMO_SUBJECTS:
            cursor = conn.execute(
                """
                INSERT INTO subjects (code, name, attended, total, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (code, name, attended, total, now),
            )
            subj_id = cursor.lastrowid
            conn.execute(
                """
                INSERT INTO attendance_logs
                (subject_id, subject_name, action, prev_attended, prev_total, new_attended, new_total, timestamp)
                VALUES (?, ?, 'SEED', 0, 0, ?, ?, ?)
                """,
                (subj_id, name, attended, total, now),
            )

    def reset_demo_data(self) -> None:
        """Clear all subjects/logs and restore the 6 sample B.Tech CSE subjects."""
        with self._connect() as conn:
            conn.execute("DELETE FROM attendance_logs")
            conn.execute("DELETE FROM subjects")
            conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES ('target_percentage', '75')"
            )
            self._insert_demo_subjects(conn)

    def get_target_percentage(self) -> float:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT value FROM settings WHERE key = 'target_percentage'"
            ).fetchone()
            try:
                return float(row["value"]) if row else 75.0
            except (TypeError, ValueError):
                return 75.0

    def set_target_percentage(self, target: float) -> float:
        clamped = max(1.0, min(99.0, round(float(target), 2)))
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES ('target_percentage', ?)",
                (str(clamped),),
            )
        return clamped

    def list_subjects(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, code, name, attended, total, created_at FROM subjects ORDER BY id ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    def get_subject(self, subject_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, code, name, attended, total, created_at FROM subjects WHERE id = ?",
                (subject_id,),
            ).fetchone()
            return dict(row) if row else None

    def add_subject(self, code: str, name: str, attended: int = 0, total: int = 0) -> Dict[str, Any]:
        code = code.strip().upper()[:16] or "SUB"
        name = name.strip()[:80]
        if not name:
            raise ValueError("Subject name is required.")
        attended = max(0, int(attended))
        total = max(attended, int(total))
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO subjects (code, name, attended, total, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (code, name, attended, total, now),
            )
            subj_id = cursor.lastrowid
            conn.execute(
                """
                INSERT INTO attendance_logs
                (subject_id, subject_name, action, prev_attended, prev_total, new_attended, new_total, timestamp)
                VALUES (?, ?, 'CREATED', 0, 0, ?, ?, ?)
                """,
                (subj_id, name, attended, total, now),
            )
        return self.get_subject(subj_id)  # type: ignore[return-value]

    def mark_attendance(self, subject_id: int, present: bool) -> Optional[Dict[str, Any]]:
        """Increment total by 1, and attended by 1 if `present` is True."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, name, attended, total FROM subjects WHERE id = ?",
                (subject_id,),
            ).fetchone()
            if not row:
                return None

            prev_att = int(row["attended"])
            prev_tot = int(row["total"])
            new_att = prev_att + (1 if present else 0)
            new_tot = prev_tot + 1
            action = "PRESENT" if present else "ABSENT"
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            conn.execute(
                "UPDATE subjects SET attended = ?, total = ? WHERE id = ?",
                (new_att, new_tot, subject_id),
            )
            conn.execute(
                """
                INSERT INTO attendance_logs
                (subject_id, subject_name, action, prev_attended, prev_total, new_attended, new_total, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (subject_id, row["name"], action, prev_att, prev_tot, new_att, new_tot, now),
            )
        return self.get_subject(subject_id)

    def update_subject(
        self, subject_id: int, code: str, name: str, attended: int, total: int
    ) -> Optional[Dict[str, Any]]:
        code = code.strip().upper()[:16] or "SUB"
        name = name.strip()[:80]
        if not name:
            raise ValueError("Subject name is required.")
        attended = max(0, int(attended))
        total = max(attended, int(total))

        with self._connect() as conn:
            row = conn.execute(
                "SELECT attended, total FROM subjects WHERE id = ?",
                (subject_id,),
            ).fetchone()
            if not row:
                return None

            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                "UPDATE subjects SET code = ?, name = ?, attended = ?, total = ? WHERE id = ?",
                (code, name, attended, total, subject_id),
            )
            conn.execute(
                """
                INSERT INTO attendance_logs
                (subject_id, subject_name, action, prev_attended, prev_total, new_attended, new_total, timestamp)
                VALUES (?, ?, 'EDITED', ?, ?, ?, ?, ?)
                """,
                (subject_id, name, row["attended"], row["total"], attended, total, now),
            )
        return self.get_subject(subject_id)

    def delete_subject(self, subject_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
            return cursor.rowcount > 0

    def undo_last_action(self) -> Optional[Dict[str, Any]]:
        """Revert the most recent PRESENT/ABSENT/EDITED log entry."""
        with self._connect() as conn:
            log = conn.execute(
                """
                SELECT * FROM attendance_logs
                WHERE action IN ('PRESENT', 'ABSENT', 'EDITED')
                ORDER BY id DESC LIMIT 1
                """
            ).fetchone()
            if not log:
                return None

            conn.execute(
                "UPDATE subjects SET attended = ?, total = ? WHERE id = ?",
                (log["prev_attended"], log["prev_total"], log["subject_id"]),
            )
            conn.execute("DELETE FROM attendance_logs WHERE id = ?", (log["id"],))
            return {
                "subject_id": log["subject_id"],
                "subject_name": log["subject_name"],
                "reverted_action": log["action"],
            }

    def get_recent_logs(self, limit: int = 12) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, subject_id, subject_name, action,
                       prev_attended, prev_total, new_attended, new_total, timestamp
                FROM attendance_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
