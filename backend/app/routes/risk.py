from typing import List
from fastapi import APIRouter
from app.db import get_conn
from app.schemas import RiskPredictRequest, RiskPredictResponse
from app.services.risk_model import predict_ticket_risk

router = APIRouter(prefix="/api/risk", tags=["Sprint Risk ML"])


@router.post("/predict", response_model=RiskPredictResponse)
def predict_risk(payload: RiskPredictRequest):
    prob, level, model_name, contributions, recs = predict_ticket_risk(
        {
            "story_points": payload.story_points,
            "dependency_count": payload.dependency_count,
            "reviewer_load": payload.reviewer_load,
            "pr_churn_lines": payload.pr_churn_lines,
            "spec_revisions": payload.spec_revisions,
            "cross_team_handoffs": payload.cross_team_handoffs,
            "ambiguity_score": payload.ambiguity_score,
            "has_unanswered_question": 1 if payload.has_unanswered_question else 0,
            "is_cross_lingual": 1 if payload.is_cross_lingual else 0,
        }
    )
    return RiskPredictResponse(
        delay_probability=prob,
        risk_level=level,
        model_name=model_name,
        contributions=contributions,
        recommendations=recs,
    )


@router.get("/tickets")
def get_sprint_ticket_risks() -> List[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM tickets ORDER BY delay_probability DESC").fetchall()

    results = []
    for r in rows:
        t = dict(r)
        prob, level, model_name, contributions, recs = predict_ticket_risk(
            {
                "story_points": t["story_points"],
                "dependency_count": t["dependency_count"],
                "reviewer_load": t["reviewer_load"],
                "pr_churn_lines": t["pr_churn_lines"],
                "spec_revisions": t["spec_revisions"],
                "cross_team_handoffs": t["cross_team_handoffs"],
                "ambiguity_score": t["ambiguity_score"],
                "has_unanswered_question": t["has_unanswered_question"],
                "is_cross_lingual": 1 if t["source_lang"] == "jp" else 0,
            }
        )
        results.append(
            {
                "ticket_key": t["ticket_key"],
                "title": t["title"],
                "source_lang": t["source_lang"],
                "status": t["status"],
                "team": t["team"],
                "story_points": t["story_points"],
                "dependency_count": t["dependency_count"],
                "reviewer_load": t["reviewer_load"],
                "pr_churn_lines": t["pr_churn_lines"],
                "spec_revisions": t["spec_revisions"],
                "cross_team_handoffs": t["cross_team_handoffs"],
                "ambiguity_score": t["ambiguity_score"],
                "has_unanswered_question": bool(t["has_unanswered_question"]),
                "delay_probability": prob,
                "risk_level": level,
                "model_name": model_name,
                "contributions": [c.model_dump() for c in contributions],
                "recommendations": recs,
            }
        )
    return results
