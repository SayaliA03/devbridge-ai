"""DevBridge AI — FastAPI entrypoint with auto-seeding and ML model initialization."""

import json
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import CORS_ORIGINS, GEMINI_API_KEY
from app.db import get_conn, init_db
from app.routes import evaluation, glossary, overview, pr_checks, risk, search, tickets
from app.services.nlp_engine import analyze_ticket_sync
from app.services.pr_checker import analyze_pr_consistency
from app.services.risk_model import load_bundle, predict_ticket_risk
from app.services.seed_data import SEED_GLOSSARY, SEED_PR_CHECKS, SEED_TICKETS


def seed_database_if_empty() -> None:
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        glossary_count = conn.execute("SELECT COUNT(*) FROM glossary").fetchone()[0]
        if glossary_count == 0:
            for jp_term, reading, en_term, category, note in SEED_GLOSSARY:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO glossary (jp_term, reading, en_term, category, context_note, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (jp_term, reading, en_term, category, note, now),
                )

        glossary_rows = [dict(r) for r in conn.execute("SELECT * FROM glossary").fetchall()]

        ticket_count = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        if ticket_count == 0:
            for item in SEED_TICKETS:
                analysis = analyze_ticket_sync(item["title"], item["raw_text"], glossary_rows)
                prob, risk_level, _, _, _ = predict_ticket_risk(
                    {
                        "story_points": item["story_points"],
                        "dependency_count": item["dependency_count"],
                        "reviewer_load": item["reviewer_load"],
                        "pr_churn_lines": item["pr_churn_lines"],
                        "spec_revisions": item["spec_revisions"],
                        "cross_team_handoffs": item["cross_team_handoffs"],
                        "ambiguity_score": analysis["ambiguity_score"],
                        "has_unanswered_question": item["has_unanswered_question"],
                        "is_cross_lingual": 1 if analysis["source_lang"] == "jp" else 0,
                    }
                )
                conn.execute(
                    """
                    INSERT OR IGNORE INTO tickets (
                        ticket_key, title, source_lang, raw_text, english_summary,
                        implied_urgency, urgency_score, ambiguity_score,
                        keigo_signals, acceptance_criteria, matched_glossary,
                        story_points, dependency_count, reviewer_load, pr_churn_lines,
                        spec_revisions, cross_team_handoffs, has_unanswered_question,
                        delay_probability, risk_level, status, team, sprint_name, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["ticket_key"],
                        item["title"],
                        analysis["source_lang"],
                        item["raw_text"],
                        analysis["english_summary"],
                        analysis["implied_urgency"],
                        analysis["urgency_score"],
                        analysis["ambiguity_score"],
                        json.dumps(analysis["keigo_signals"], ensure_ascii=False),
                        json.dumps(analysis["acceptance_criteria"], ensure_ascii=False),
                        json.dumps([g.model_dump() for g in analysis["matched_glossary"]], ensure_ascii=False),
                        item["story_points"],
                        item["dependency_count"],
                        item["reviewer_load"],
                        item["pr_churn_lines"],
                        item["spec_revisions"],
                        item["cross_team_handoffs"],
                        item["has_unanswered_question"],
                        prob,
                        risk_level,
                        item["status"],
                        item["team"],
                        item["sprint_name"],
                        now,
                    ),
                )

        pr_count = conn.execute("SELECT COUNT(*) FROM pr_checks").fetchone()[0]
        if pr_count == 0:
            for item in SEED_PR_CHECKS:
                res = analyze_pr_consistency(item["spec_text"], item["diff_text"])
                conn.execute(
                    """
                    INSERT INTO pr_checks (
                        ticket_key, pr_title, pr_url, repo_name, spec_text, diff_text,
                        match_score, verdict, requirement_results, unrequested_changes,
                        summary, files_changed, additions, deletions, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["ticket_key"],
                        item["pr_title"],
                        item["pr_url"],
                        item["repo_name"],
                        item["spec_text"],
                        item["diff_text"],
                        res["match_score"],
                        res["verdict"],
                        json.dumps([r.model_dump() for r in res["requirement_results"]], ensure_ascii=False),
                        json.dumps(res["unrequested_changes"], ensure_ascii=False),
                        res["summary"],
                        res["files_changed"],
                        res["additions"],
                        res["deletions"],
                        now,
                    ),
                )


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    load_bundle()
    seed_database_if_empty()
    yield


app = FastAPI(
    title="DevBridge AI API",
    description="Cross-Lingual Engineering Intelligence & Spec-to-PR Consistency Platform for Japan-Global IT Teams.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(overview.router)
app.include_router(tickets.router)
app.include_router(pr_checks.router)
app.include_router(risk.router)
app.include_router(search.router)
app.include_router(glossary.router)
app.include_router(evaluation.router)


STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def serve_web_app():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {
        "service": "DevBridge AI",
        "docs": "/docs",
        "health": "/api/health",
    }


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": "DevBridge AI",
        "version": "1.0.0",
        "llm_mode": "gemini-enabled" if GEMINI_API_KEY else "hybrid-local",
    }
