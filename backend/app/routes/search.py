from fastapi import APIRouter
from app.db import get_conn, parse_json_field
from app.schemas import SearchRequest, SearchResponse
from app.services.semantic_engine import cross_lingual_search

router = APIRouter(prefix="/api/search", tags=["Semantic Search"])


@router.post("", response_model=SearchResponse)
def semantic_search(payload: SearchRequest):
    with get_conn() as conn:
        raw_tickets = conn.execute("SELECT * FROM tickets").fetchall()
        tickets = []
        for r in raw_tickets:
            d = dict(r)
            d["acceptance_criteria"] = parse_json_field(d.get("acceptance_criteria", "[]"), [])
            tickets.append(d)
        pr_checks = [dict(r) for r in conn.execute("SELECT * FROM pr_checks").fetchall()]
        glossary = [dict(r) for r in conn.execute("SELECT * FROM glossary").fetchall()]

    items, expanded_terms, total_indexed = cross_lingual_search(
        query=payload.query,
        tickets=tickets,
        pr_checks=pr_checks,
        glossary_rows=glossary,
        top_k=payload.top_k,
        source_filter=payload.source_filter,
    )
    return SearchResponse(
        query=payload.query,
        expanded_terms=expanded_terms,
        results=items,
        total_indexed=total_indexed,
    )
