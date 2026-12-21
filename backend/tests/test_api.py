"""Automated pytest suite verifying DevBridge AI API, NLP, PR checker, and ML pipeline."""

from fastapi.testclient import TestClient
from app.main import app


def test_health_endpoint():
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


def test_overview_seeded():
    with TestClient(app) as client:
        resp = client.get("/api/overview")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_tickets"] >= 10
        assert data["glossary_terms_count"] >= 20
        assert 0.0 <= data["top_model_auc"] <= 1.0


def test_keigo_ticket_analysis():
    with TestClient(app) as client:
        resp = client.post(
            "/api/tickets/analyze",
            json={
                "title": "Urgent payment retry race condition",
                "raw_text": (
                    "決済画面で二重送信が発生するため、少し対応が難しいかもしれませんが今週中に"
                    "排他制御の修正をご検討いただけますと幸いです。"
                ),
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["source_lang"] == "jp"
        assert data["implied_urgency"] in ("High", "Critical")
        assert len(data["keigo_signals"]) >= 1
        assert len(data["matched_glossary"]) >= 2


def test_spec_to_pr_consistency_check():
    with TestClient(app) as client:
        resp = client.post(
            "/api/pr-checks/analyze",
            json={
                "ticket_key": "DB-TEST",
                "pr_title": "feat: add redis cache",
                "spec_text": "- Add Redis cache with TTL\n- Encrypt PII data at rest",
                "diff_text": (
                    "diff --git a/cache.py b/cache.py\n"
                    "+++ b/cache.py\n"
                    "+redis_client.setex('k', 600, val)\n"
                ),
                "save_record": False,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        statuses = [r["status"] for r in data["requirement_results"]]
        assert "Covered" in statuses
        assert "Missing" in statuses


def test_risk_prediction_and_attribution():
    with TestClient(app) as client:
        resp = client.post(
            "/api/risk/predict",
            json={
                "story_points": 13,
                "dependency_count": 5,
                "reviewer_load": 0.9,
                "pr_churn_lines": 650,
                "spec_revisions": 4,
                "cross_team_handoffs": 4,
                "ambiguity_score": 72,
                "has_unanswered_question": True,
                "is_cross_lingual": True,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["risk_level"] in ("High", "Critical")
        assert len(data["contributions"]) > 0


def test_cross_lingual_search_and_evaluation():
    with TestClient(app) as client:
        s_resp = client.post("/api/search", json={"query": "payment double charge idempotency", "top_k": 5})
        assert s_resp.status_code == 200
        assert len(s_resp.json()["results"]) > 0

        e_resp = client.get("/api/evaluation")
        assert e_resp.status_code == 200
        ev = e_resp.json()
        assert "ml_risk_model" in ev
        assert "cross_lingual_retrieval" in ev
