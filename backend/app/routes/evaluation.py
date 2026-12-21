from fastapi import APIRouter
from app.db import get_conn
from app.services.risk_model import load_metrics, train_and_save_models
from app.services.semantic_engine import evaluate_retrieval_benchmark

router = APIRouter(prefix="/api/evaluation", tags=["Model Evaluation"])


@router.get("")
def get_evaluation():
    ml_metrics = load_metrics()
    with get_conn() as conn:
        tickets = [dict(r) for r in conn.execute("SELECT * FROM tickets").fetchall()]
        glossary = [dict(r) for r in conn.execute("SELECT * FROM glossary").fetchall()]
    retrieval_metrics = evaluate_retrieval_benchmark(tickets, glossary)
    return {
        "ml_risk_model": ml_metrics,
        "cross_lingual_retrieval": retrieval_metrics,
    }


@router.post("/retrain")
def retrain_models():
    ml_metrics = train_and_save_models()
    return {"status": "retrained", "ml_risk_model": ml_metrics}
