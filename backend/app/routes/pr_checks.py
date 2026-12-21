import json
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, HTTPException
from app.db import get_conn, parse_json_field
from app.schemas import GitHubPRFetchRequest, GitHubPRFetchResponse, PRCheckRequest, PRCheckResponse
from app.services.github_client import fetch_github_pr
from app.services.pr_checker import analyze_pr_consistency

router = APIRouter(prefix="/api/pr-checks", tags=["PR Consistency"])


def _row_to_pr_check(row) -> PRCheckResponse:
    d = dict(row)
    d["requirement_results"] = parse_json_field(d.get("requirement_results", "[]"), [])
    d["unrequested_changes"] = parse_json_field(d.get("unrequested_changes", "[]"), [])
    return PRCheckResponse(**d)


@router.get("", response_model=List[PRCheckResponse])
def list_pr_checks():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM pr_checks ORDER BY id DESC").fetchall()
    return [_row_to_pr_check(r) for r in rows]


@router.post("/analyze", response_model=PRCheckResponse)
def analyze_pr(payload: PRCheckRequest):
    analysis = analyze_pr_consistency(payload.spec_text, payload.diff_text)
    now = datetime.now(timezone.utc).isoformat()
    record_id = None

    if payload.save_record:
        with get_conn() as conn:
            cursor = conn.execute(
                """
                INSERT INTO pr_checks (
                    ticket_key, pr_title, pr_url, repo_name, spec_text, diff_text,
                    match_score, verdict, requirement_results, unrequested_changes,
                    summary, files_changed, additions, deletions, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.ticket_key,
                    payload.pr_title,
                    payload.pr_url,
                    payload.repo_name,
                    payload.spec_text,
                    payload.diff_text,
                    analysis["match_score"],
                    analysis["verdict"],
                    json.dumps([r.model_dump() for r in analysis["requirement_results"]], ensure_ascii=False),
                    json.dumps(analysis["unrequested_changes"], ensure_ascii=False),
                    analysis["summary"],
                    analysis["files_changed"],
                    analysis["additions"],
                    analysis["deletions"],
                    now,
                ),
            )
            record_id = cursor.lastrowid

    return PRCheckResponse(
        id=record_id,
        ticket_key=payload.ticket_key,
        pr_title=payload.pr_title,
        pr_url=payload.pr_url,
        repo_name=payload.repo_name,
        spec_text=payload.spec_text,
        diff_text=payload.diff_text,
        match_score=analysis["match_score"],
        verdict=analysis["verdict"],
        requirement_results=analysis["requirement_results"],
        unrequested_changes=analysis["unrequested_changes"],
        summary=analysis["summary"],
        files_changed=analysis["files_changed"],
        additions=analysis["additions"],
        deletions=analysis["deletions"],
        created_at=now,
    )


@router.post("/fetch-github", response_model=GitHubPRFetchResponse)
async def fetch_pr_from_github(payload: GitHubPRFetchRequest):
    try:
        pr_data = await fetch_github_pr(payload.pr_url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"GitHub API error: {exc}") from exc
    return GitHubPRFetchResponse(**pr_data)
