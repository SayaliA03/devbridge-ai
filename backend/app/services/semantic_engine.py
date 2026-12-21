"""Cross-lingual hybrid semantic retriever, duplicate detector, and Recall@K/MRR evaluator."""

from typing import List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.schemas import DuplicateCandidate, SearchResultItem
from app.services.nlp_engine import expand_text_with_glossary
from app.services.seed_data import RETRIEVAL_EVAL_QUERIES


def _build_corpus_vector(texts: List[str]):
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=1,
        token_pattern=r"(?u)\b\w+\b",
    )
    matrix = vectorizer.fit_transform(texts)
    return vectorizer, matrix


def find_duplicates(
    query_text: str,
    existing_tickets: List[dict],
    glossary_rows: List[dict],
    threshold: float = 0.25,
    exclude_key: str = "",
    top_k: int = 4,
) -> List[DuplicateCandidate]:
    candidates = [t for t in existing_tickets if t["ticket_key"] != exclude_key]
    if not candidates or not query_text.strip():
        return []

    query_expanded, _ = expand_text_with_glossary(query_text, glossary_rows)
    doc_texts = []
    for t in candidates:
        combined = f"{t['title']} {t['english_summary']} {t['raw_text']}"
        expanded, _ = expand_text_with_glossary(combined, glossary_rows)
        doc_texts.append(expanded)

    vectorizer, matrix = _build_corpus_vector(doc_texts + [query_expanded])
    query_vec = matrix[-1]
    doc_matrix = matrix[:-1]
    sims = cosine_similarity(query_vec, doc_matrix).flatten()

    ranked_indices = np.argsort(sims)[::-1]
    results: List[DuplicateCandidate] = []
    for idx in ranked_indices[:top_k]:
        score = float(sims[idx])
        if score >= threshold:
            t = candidates[int(idx)]
            results.append(
                DuplicateCandidate(
                    ticket_key=t["ticket_key"],
                    title=t["title"],
                    source_lang=t["source_lang"],
                    similarity=round(score, 3),
                    implied_urgency=t["implied_urgency"],
                    status=t["status"],
                )
            )
    return results


def cross_lingual_search(
    query: str,
    tickets: List[dict],
    pr_checks: List[dict],
    glossary_rows: List[dict],
    top_k: int = 6,
    source_filter: str = "all",
) -> Tuple[List[SearchResultItem], List[str], int]:
    docs = []
    raw_texts = []

    for t in tickets:
        if source_filter in ("jp", "en") and t["source_lang"] != source_filter:
            continue
        combined = f"{t['title']} {t['english_summary']} {t['raw_text']} {' '.join(t.get('acceptance_criteria', []))}"
        expanded, _ = expand_text_with_glossary(combined, glossary_rows)
        raw_texts.append(expanded)
        docs.append(
            {
                "doc_type": "ticket",
                "ref_id": t["ticket_key"],
                "title": t["title"],
                "source_lang": t["source_lang"],
                "snippet": t["english_summary"][:180],
                "meta": {
                    "urgency": t["implied_urgency"],
                    "risk_level": t["risk_level"],
                    "status": t["status"],
                },
            }
        )

    for p in pr_checks:
        if source_filter == "jp":
            continue
        combined = f"{p['pr_title']} {p['spec_text']} {p['summary']}"
        expanded, _ = expand_text_with_glossary(combined, glossary_rows)
        raw_texts.append(expanded)
        docs.append(
            {
                "doc_type": "pr_check",
                "ref_id": p["ticket_key"],
                "title": p["pr_title"],
                "source_lang": "en",
                "snippet": p["summary"][:180],
                "meta": {
                    "match_score": p["match_score"],
                    "verdict": p["verdict"],
                    "repo": p["repo_name"],
                },
            }
        )

    for g in glossary_rows:
        if source_filter == "en":
            continue
        combined = f"{g['jp_term']} {g['reading']} {g['en_term']} {g['context_note']}"
        raw_texts.append(combined)
        docs.append(
            {
                "doc_type": "glossary",
                "ref_id": g["category"],
                "title": f"{g['jp_term']} → {g['en_term']}",
                "source_lang": "jp",
                "snippet": g.get("context_note", ""),
                "meta": {"reading": g.get("reading", ""), "category": g["category"]},
            }
        )

    if not raw_texts:
        return [], [], 0

    query_expanded, expanded_terms = expand_text_with_glossary(query, glossary_rows)
    _, matrix = _build_corpus_vector(raw_texts + [query_expanded])
    sims = cosine_similarity(matrix[-1], matrix[:-1]).flatten()

    ranked = np.argsort(sims)[::-1][:top_k]
    items: List[SearchResultItem] = []
    for idx in ranked:
        score = float(sims[idx])
        if score <= 0.01:
            continue
        doc = docs[int(idx)]
        items.append(
            SearchResultItem(
                doc_type=doc["doc_type"],
                ref_id=doc["ref_id"],
                title=doc["title"],
                source_lang=doc["source_lang"],
                snippet=doc["snippet"],
                score=round(score, 3),
                meta=doc["meta"],
            )
        )
    return items, expanded_terms, len(raw_texts)


def evaluate_retrieval_benchmark(tickets: List[dict], glossary_rows: List[dict]) -> dict:
    """Compare raw keyword baseline vs glossary-bridged hybrid retriever on labeled bilingual queries."""
    if not tickets:
        return {
            "queries_evaluated": 0,
            "baseline_recall_at_3": 0.0,
            "hybrid_recall_at_3": 0.0,
            "baseline_mrr": 0.0,
            "hybrid_mrr": 0.0,
        }

    baseline_docs = [t["raw_text"] for t in tickets]
    hybrid_docs = [
        expand_text_with_glossary(
            f"{t['title']} {t['english_summary']} {t['raw_text']}",
            glossary_rows,
        )[0]
        for t in tickets
    ]
    keys = [t["ticket_key"] for t in tickets]

    def _run(docs: List[str], expand_query: bool) -> Tuple[float, float]:
        recalls = []
        rrs = []
        for q, expected in RETRIEVAL_EVAL_QUERIES:
            q_text = expand_text_with_glossary(q, glossary_rows)[0] if expand_query else q
            _, mat = _build_corpus_vector(docs + [q_text])
            sims = cosine_similarity(mat[-1], mat[:-1]).flatten()
            ranked_keys = [keys[int(i)] for i in np.argsort(sims)[::-1]]

            top3 = set(ranked_keys[:3])
            expected_set = set(expected)
            hits = len(top3.intersection(expected_set))
            recalls.append(hits / max(len(expected_set), 1))

            rr = 0.0
            for rank, k in enumerate(ranked_keys, start=1):
                if k in expected_set:
                    rr = 1.0 / rank
                    break
            rrs.append(rr)
        return round(float(np.mean(recalls)), 3), round(float(np.mean(rrs)), 3)

    base_r3, base_mrr = _run(baseline_docs, expand_query=False)
    hyb_r3, hyb_mrr = _run(hybrid_docs, expand_query=True)

    return {
        "queries_evaluated": len(RETRIEVAL_EVAL_QUERIES),
        "baseline_recall_at_3": base_r3,
        "hybrid_recall_at_3": hyb_r3,
        "baseline_mrr": base_mrr,
        "hybrid_mrr": hyb_mrr,
    }
