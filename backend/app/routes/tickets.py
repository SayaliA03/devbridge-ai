import json
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, HTTPException
from app.db import get_conn, parse_json_field
from app.schemas import TicketAnalyzeRequest, TicketAnalyzeResponse, TicketBase, TicketResponse
from app.services.nlp_engine import _try_gemini_summary, analyze_ticket_sync
from app.services.risk_model import predict_ticket_risk
from app.services.semantic_engine import find_duplicates

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])


def _row_to_ticket_dict(row) -> dict:
    d = dict(row)
    d["keigo_signals"] = parse_json_field(d.get("keigo_signals", "[]"), [])
    d["acceptance_criteria"] = parse_json_field(d.get("acceptance_criteria", "[]"), [])
    d["matched_glossary"] = parse_json_field(d.get("matched_glossary", "[]"), [])
    d["has_unanswered_question"] = bool(d.get("has_unanswered_question", 0))
    return d


def _load_glossary_and_tickets():
    with get_conn() as conn:
        glossary = [dict(r) for r in conn.execute("SELECT * FROM glossary").fetchall()]
        tickets = [_row_to_ticket_dict(r) for r in conn.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()]
    return glossary, tickets


@router.get("", response_model=List[TicketResponse])
def list_tickets():
    glossary, tickets = _load_glossary_and_tickets()
    responses: List[TicketResponse] = []
    for t in tickets:
        dups = find_duplicates(
            f"{t['title']} {t['english_summary']} {t['raw_text']}",
            tickets,
            glossary,
            threshold=0.22,
            exclude_key=t["ticket_key"],
            top_k=3,
        )
        responses.append(TicketResponse(**t, duplicates=dups))
    return responses


@router.post("/analyze", response_model=TicketAnalyzeResponse)
async def analyze_ticket_preview(payload: TicketAnalyzeRequest):
    glossary, tickets = _load_glossary_and_tickets()
    result = analyze_ticket_sync(payload.title, payload.raw_text, glossary)

    # Optional Gemini API enrichment when GEMINI_API_KEY is configured
    gemini_summary = await _try_gemini_summary(
        payload.raw_text, payload.title, result["matched_glossary"]
    )
    if gemini_summary:
        result["english_summary"] = gemini_summary
        result["analysis_mode"] = "gemini-enriched"

    duplicates = find_duplicates(
        f"{payload.title} {result['english_summary']} {payload.raw_text}",
        tickets,
        glossary,
        threshold=payload.duplicate_threshold,
        top_k=4,
    )
    return TicketAnalyzeResponse(**result, duplicates=duplicates)


@router.post("", response_model=TicketResponse, status_code=201)
async def create_ticket(payload: TicketBase):
    glossary, existing = _load_glossary_and_tickets()
    analysis = analyze_ticket_sync(payload.title, payload.raw_text, glossary)

    gemini_summary = await _try_gemini_summary(
        payload.raw_text, payload.title, analysis["matched_glossary"]
    )
    if gemini_summary:
        analysis["english_summary"] = gemini_summary

    risk_prob, risk_level, _, _, _ = predict_ticket_risk(
        {
            "story_points": payload.story_points,
            "dependency_count": payload.dependency_count,
            "reviewer_load": payload.reviewer_load,
            "pr_churn_lines": payload.pr_churn_lines,
            "spec_revisions": payload.spec_revisions,
            "cross_team_handoffs": payload.cross_team_handoffs,
            "ambiguity_score": analysis["ambiguity_score"],
            "has_unanswered_question": 1 if payload.has_unanswered_question else 0,
            "is_cross_lingual": 1 if analysis["source_lang"] == "jp" else 0,
        }
    )

    ticket_key = (payload.ticket_key or "").strip().upper()
    if not ticket_key:
        ticket_key = f"DB-{101 + len(existing) + 1}"

    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        exists = conn.execute("SELECT 1 FROM tickets WHERE ticket_key = ?", (ticket_key,)).fetchone()
        if exists:
            ticket_key = f"{ticket_key}-{len(existing) + 1}"
        cursor = conn.execute(
            """
            INSERT INTO tickets (
                ticket_key, title, source_lang, raw_text, english_summary,
                implied_urgency, urgency_score, ambiguity_score,
                keigo_signals, acceptance_criteria, matched_glossary,
                story_points, dependency_count, reviewer_load, pr_churn_lines,
                spec_revisions, cross_team_handoffs, has_unanswered_question,
                delay_probability, risk_level, status, team, sprint_name, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ticket_key,
                payload.title,
                analysis["source_lang"],
                payload.raw_text,
                analysis["english_summary"],
                analysis["implied_urgency"],
                analysis["urgency_score"],
                analysis["ambiguity_score"],
                json.dumps(analysis["keigo_signals"], ensure_ascii=False),
                json.dumps(analysis["acceptance_criteria"], ensure_ascii=False),
                json.dumps([g.model_dump() for g in analysis["matched_glossary"]], ensure_ascii=False),
                payload.story_points,
                payload.dependency_count,
                payload.reviewer_load,
                payload.pr_churn_lines,
                payload.spec_revisions,
                payload.cross_team_handoffs,
                1 if payload.has_unanswered_question else 0,
                risk_prob,
                risk_level,
                payload.status,
                payload.team,
                payload.sprint_name,
                now,
            ),
        )
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (new_id,)).fetchone()

    ticket_dict = _row_to_ticket_dict(row)
    dups = find_duplicates(
        f"{ticket_dict['title']} {ticket_dict['english_summary']} {ticket_dict['raw_text']}",
        existing,
        glossary,
        threshold=0.22,
        top_k=3,
    )
    return TicketResponse(**ticket_dict, duplicates=dups)


@router.delete("/{ticket_key}")
def delete_ticket(ticket_key: str):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM tickets WHERE ticket_key = ?", (ticket_key.upper(),))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Ticket not found")
    return {"deleted": ticket_key.upper()}
