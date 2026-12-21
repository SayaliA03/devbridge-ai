from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, HTTPException
from app.db import get_conn
from app.schemas import GlossaryCreate, GlossaryEntry

router = APIRouter(prefix="/api/glossary", tags=["IT Glossary"])


@router.get("", response_model=List[GlossaryEntry])
def list_glossary():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM glossary ORDER BY category, jp_term").fetchall()
    return [GlossaryEntry(**dict(r)) for r in rows]


@router.post("", response_model=GlossaryEntry, status_code=201)
def add_glossary_term(payload: GlossaryCreate):
    now = datetime.now(timezone.utc).isoformat()
    try:
        with get_conn() as conn:
            cursor = conn.execute(
                """
                INSERT INTO glossary (jp_term, reading, en_term, category, context_note, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.jp_term.strip(),
                    payload.reading.strip(),
                    payload.en_term.strip(),
                    payload.category.strip() or "Engineering",
                    payload.context_note.strip(),
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM glossary WHERE id = ?", (cursor.lastrowid,)).fetchone()
    except Exception as exc:
        raise HTTPException(status_code=409, detail="Japanese term already exists in glossary.") from exc
    return GlossaryEntry(**dict(row))


@router.delete("/{term_id}")
def delete_glossary_term(term_id: int):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM glossary WHERE id = ?", (term_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Glossary term not found")
    return {"deleted": term_id}
