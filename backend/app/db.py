import json
import sqlite3
from contextlib import contextmanager
from typing import Iterator
from app.config import DATABASE_PATH


def ensure_db_dir() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    ensure_db_dir()
    conn = sqlite3.connect(str(DATABASE_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS glossary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jp_term TEXT NOT NULL UNIQUE,
                reading TEXT NOT NULL DEFAULT '',
                en_term TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'Engineering',
                context_note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_key TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                source_lang TEXT NOT NULL,
                raw_text TEXT NOT NULL,
                english_summary TEXT NOT NULL,
                implied_urgency TEXT NOT NULL,
                urgency_score INTEGER NOT NULL,
                ambiguity_score INTEGER NOT NULL,
                keigo_signals TEXT NOT NULL DEFAULT '[]',
                acceptance_criteria TEXT NOT NULL DEFAULT '[]',
                matched_glossary TEXT NOT NULL DEFAULT '[]',
                story_points INTEGER NOT NULL DEFAULT 3,
                dependency_count INTEGER NOT NULL DEFAULT 1,
                reviewer_load REAL NOT NULL DEFAULT 0.5,
                pr_churn_lines INTEGER NOT NULL DEFAULT 120,
                spec_revisions INTEGER NOT NULL DEFAULT 1,
                cross_team_handoffs INTEGER NOT NULL DEFAULT 2,
                has_unanswered_question INTEGER NOT NULL DEFAULT 0,
                delay_probability REAL NOT NULL DEFAULT 0.0,
                risk_level TEXT NOT NULL DEFAULT 'Low',
                status TEXT NOT NULL DEFAULT 'In Review',
                team TEXT NOT NULL DEFAULT 'Tokyo-Pune Core',
                sprint_name TEXT NOT NULL DEFAULT 'Sprint 24',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS pr_checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_key TEXT NOT NULL,
                pr_title TEXT NOT NULL,
                pr_url TEXT NOT NULL DEFAULT '',
                repo_name TEXT NOT NULL DEFAULT 'devbridge/payments-platform',
                spec_text TEXT NOT NULL,
                diff_text TEXT NOT NULL,
                match_score INTEGER NOT NULL,
                verdict TEXT NOT NULL,
                requirement_results TEXT NOT NULL DEFAULT '[]',
                unrequested_changes TEXT NOT NULL DEFAULT '[]',
                summary TEXT NOT NULL,
                files_changed INTEGER NOT NULL DEFAULT 0,
                additions INTEGER NOT NULL DEFAULT 0,
                deletions INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );
            """
        )


def parse_json_field(value: str, fallback):
    try:
        return json.loads(value) if value else fallback
    except Exception:
        return fallback
