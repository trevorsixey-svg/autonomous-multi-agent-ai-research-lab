"""SQLite persistence for research reports and agent execution history."""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from research_lab.models import ResearchReport


class RunStore:
    """Small durable store suitable for a single-user research demonstrator."""

    def __init__(self, database_path: str | Path | None = None) -> None:
        configured = database_path or os.getenv("RESEARCH_LAB_DB", "data/research_lab.db")
        self.database_path = Path(configured)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialise()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """Yield a transactional SQLite connection and always close it."""
        connection = sqlite3.connect(self.database_path, timeout=15)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialise(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS research_runs (
                    run_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    question TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    status TEXT NOT NULL,
                    quality_score REAL NOT NULL,
                    report_json TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    sequence INTEGER NOT NULL,
                    agent TEXT NOT NULL,
                    status TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    duration_ms INTEGER NOT NULL,
                    occurred_at TEXT NOT NULL,
                    FOREIGN KEY(run_id) REFERENCES research_runs(run_id)
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_research_runs_created ON research_runs(created_at)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_agent_events_run ON agent_events(run_id, sequence)"
            )

    def save_report(self, report: ResearchReport) -> None:
        payload = report.model_dump_json()
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO research_runs
                    (run_id, created_at, question, mode, status, quality_score, report_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(run_id) DO UPDATE SET
                    created_at=excluded.created_at,
                    question=excluded.question,
                    mode=excluded.mode,
                    status=excluded.status,
                    quality_score=excluded.quality_score,
                    report_json=excluded.report_json
                """,
                (
                    report.run_id,
                    report.generated_at.isoformat(),
                    report.question,
                    report.mode,
                    report.status,
                    report.quality_score,
                    payload,
                ),
            )
            connection.execute("DELETE FROM agent_events WHERE run_id = ?", (report.run_id,))
            connection.executemany(
                """
                INSERT INTO agent_events
                    (run_id, sequence, agent, status, summary, duration_ms, occurred_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        report.run_id,
                        index,
                        event.agent,
                        event.status,
                        event.summary,
                        event.duration_ms,
                        event.occurred_at.isoformat(),
                    )
                    for index, event in enumerate(report.agent_events, start=1)
                ],
            )

    def list_runs(self, limit: int = 50) -> list[dict[str, Any]]:
        safe_limit = max(1, min(int(limit), 200))
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT run_id, created_at, question, mode, status, quality_score
                FROM research_runs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_report(self, run_id: str) -> ResearchReport | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT report_json FROM research_runs WHERE run_id = ?", (run_id,)
            ).fetchone()
        if row is None:
            return None
        return ResearchReport.model_validate_json(row["report_json"])

    def get_agent_events(self, run_id: str) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT sequence, agent, status, summary, duration_ms, occurred_at
                FROM agent_events WHERE run_id = ? ORDER BY sequence
                """,
                (run_id,),
            ).fetchall()
        return [dict(row) for row in rows]
