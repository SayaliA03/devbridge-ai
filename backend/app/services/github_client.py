"""Optional live GitHub REST API client to fetch public PR metadata & unified diffs."""

import re
import httpx
from app.config import GITHUB_TOKEN

PR_URL_PATTERN = re.compile(r"github\.com/([^/]+)/([^/]+)/pull/(\d+)")


async def fetch_github_pr(pr_url: str) -> dict:
    match = PR_URL_PATTERN.search(pr_url.strip())
    if not match:
        raise ValueError("Invalid GitHub PR URL. Expected format: https://github.com/owner/repo/pull/123")

    owner, repo, number = match.group(1), match.group(2), match.group(3)
    repo = repo.removesuffix(".git")
    api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{number}"

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "DevBridge-AI/1.0",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    async with httpx.AsyncClient(timeout=12.0) as client:
        meta_resp = await client.get(api_url, headers=headers)
        if meta_resp.status_code == 404:
            raise ValueError("GitHub PR not found or repository is private (set GITHUB_TOKEN in .env).")
        meta_resp.raise_for_status()
        meta = meta_resp.json()

        diff_headers = dict(headers)
        diff_headers["Accept"] = "application/vnd.github.v3.diff"
        diff_resp = await client.get(api_url, headers=diff_headers)
        diff_resp.raise_for_status()
        diff_text = diff_resp.text[:15000]

    return {
        "pr_title": meta.get("title", f"PR #{number}"),
        "pr_url": meta.get("html_url", pr_url),
        "repo_name": f"{owner}/{repo}",
        "body": meta.get("body") or "",
        "diff_text": diff_text,
        "files_changed": int(meta.get("changed_files", 0)),
        "additions": int(meta.get("additions", 0)),
        "deletions": int(meta.get("deletions", 0)),
    }
