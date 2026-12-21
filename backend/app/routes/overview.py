from fastapi import APIRouter
from app.db import get_conn
from app.schemas import OverviewResponse
from app.services.risk_model import load_metrics

router = APIRouter(prefix="/api/overview", tags=["Overview"])


@router.get("", response_model=OverviewResponse)
def get_overview():
    with get_conn() as conn:
        tickets = [dict(r) for r in conn.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()]
        pr_checks = [dict(r) for r in conn.execute("SELECT * FROM pr_checks ORDER BY id DESC").fetchall()]
        glossary_count = conn.execute("SELECT COUNT(*) FROM glossary").fetchone()[0]

    total_tickets = len(tickets)
    high_risk_tickets = sum(1 for t in tickets if t["risk_level"] in ("High", "Critical"))
    jp_tickets_count = sum(1 for t in tickets if t["source_lang"] == "jp")
    en_tickets_count = sum(1 for t in tickets if t["source_lang"] == "en")

    avg_alignment = (
        round(sum(p["match_score"] for p in pr_checks) / len(pr_checks), 1)
        if pr_checks
        else 0.0
    )
    avg_ambiguity = (
        round(sum(t["ambiguity_score"] for t in tickets) / total_tickets, 1)
        if total_tickets
        else 0.0
    )

    # Composite sprint health metric (0-100)
    risk_penalty = (high_risk_tickets / max(total_tickets, 1)) * 35.0
    ambiguity_penalty = (avg_ambiguity / 100.0) * 18.0
    alignment_bonus = (avg_alignment / 100.0) * 20.0
    sprint_health_score = int(round(max(25, min(98, 80 + alignment_bonus - risk_penalty - ambiguity_penalty))))

    urgency_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    risk_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    for t in tickets:
        if t["implied_urgency"] in urgency_counts:
            urgency_counts[t["implied_urgency"]] += 1
        if t["risk_level"] in risk_counts:
            risk_counts[t["risk_level"]] += 1

    # Simulated 6-sprint progression reflecting onboarding of DevBridge AI
    alignment_trend = [
        {"sprint": "Sprint 19", "alignment": 61, "reworkRate": 28},
        {"sprint": "Sprint 20", "alignment": 66, "reworkRate": 24},
        {"sprint": "Sprint 21", "alignment": 71, "reworkRate": 20},
        {"sprint": "Sprint 22", "alignment": 76, "reworkRate": 16},
        {"sprint": "Sprint 23", "alignment": 81, "reworkRate": 13},
        {"sprint": "Sprint 24", "alignment": int(round(avg_alignment)) or 82, "reworkRate": 11},
    ]

    metrics = load_metrics()

    recent_tickets = [
        {
            "ticket_key": t["ticket_key"],
            "title": t["title"],
            "source_lang": t["source_lang"],
            "implied_urgency": t["implied_urgency"],
            "risk_level": t["risk_level"],
            "delay_probability": t["delay_probability"],
            "status": t["status"],
        }
        for t in tickets[:6]
    ]

    recent_pr_checks = [
        {
            "id": p["id"],
            "ticket_key": p["ticket_key"],
            "pr_title": p["pr_title"],
            "repo_name": p["repo_name"],
            "match_score": p["match_score"],
            "verdict": p["verdict"],
        }
        for p in pr_checks[:5]
    ]

    return OverviewResponse(
        total_tickets=total_tickets,
        high_risk_tickets=high_risk_tickets,
        avg_alignment_score=avg_alignment,
        avg_ambiguity_score=avg_ambiguity,
        glossary_terms_count=glossary_count,
        pr_checks_count=len(pr_checks),
        jp_tickets_count=jp_tickets_count,
        en_tickets_count=en_tickets_count,
        sprint_health_score=sprint_health_score,
        alignment_trend=alignment_trend,
        urgency_breakdown=[{"name": k, "value": v} for k, v in urgency_counts.items()],
        risk_distribution=[{"name": k, "value": v} for k, v in risk_counts.items()],
        recent_tickets=recent_tickets,
        recent_pr_checks=recent_pr_checks,
        top_model_auc=metrics.get("best_roc_auc", 0.0),
    )
