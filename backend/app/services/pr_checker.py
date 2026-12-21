"""Spec-to-PR consistency analyzer comparing requirements against unified git diffs."""

import re
from typing import Dict, List, Tuple
from app.schemas import RequirementCheckResult

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "when", "into", "before",
    "after", "every", "should", "must", "need", "add", "set", "use", "using", "are",
    "was", "were", "has", "have", "been", "all", "any", "new", "make", "sure",
}

# Domain concept bridge mapping natural-language spec words to typical code diff tokens
CONCEPT_SYNONYMS: Dict[str, List[str]] = {
    "idempotency": ["idempotency", "idempotency_key", "lock_key", "nx=true"],
    "concurrency": ["lock", "mutex", "nx=true", "atomic", "transaction"],
    "lock": ["lock", "lock_key", "nx=true", "acquire"],
    "cached": ["cache", "cached", "redis", "setex", "ttl"],
    "cache": ["cache", "cached", "redis", "setex", "ttl", "cache_key"],
    "duplicate": ["duplicate", "409", "idempotency", "already"],
    "audit": ["audit", "audit_log", "logger", "log"],
    "logging": ["logger", "log", "logging", "audit_log"],
    "retry": ["retry", "attempt", "backoff", "sleep", "2 ** attempt"],
    "timeout": ["timeout", "timeoutexception", "3.0"],
    "circuit": ["circuit", "fallback", "unavailable"],
    "monitoring": ["monitoring", "metric", "alert", "emit_monitoring_alert", "prometheus", "p95"],
    "latency": ["latency", "p95", "metric", "duration", "response_time"],
    "index": ["index", "create index", "idx_"],
    "authorization": ["role", "admin", "403", "permission", "rbac", "authorization"],
    "rbac": ["role", "admin", "403", "permission", "authorization"],
    "authentication": ["jwt", "token", "verify_jwt_token", "401", "expired", "auth"],
    "encrypt": ["encrypt", "encrypt_pii", "aes", "cipher", "kms"],
    "encrypted": ["encrypt", "encrypt_pii", "aes", "cipher", "kms"],
    "pii": ["pii", "encrypt_pii", "redact", "mask"],
    "test": ["test_", "assert", "pytest", "tests/"],
    "tests": ["test_", "assert", "pytest", "tests/"],
    "503": ["503", "status_code"],
    "csv": ["csv", "stream_csv", "export"],
    "staging": ["staging", "integration", "test_"],
    "rollback": ["rollback", "revert", "flag"],
}


def parse_requirements(spec_text: str) -> List[str]:
    reqs = []
    for line in spec_text.splitlines():
        cleaned = line.strip()
        if not cleaned:
            continue
        cleaned = re.sub(r"^[-*•\d.)]+\s*", "", cleaned).strip()
        if len(cleaned) >= 8:
            reqs.append(cleaned)
    return reqs[:10] if reqs else [spec_text.strip()]


def parse_diff_stats(diff_text: str) -> Tuple[List[str], List[str], int, int]:
    files = []
    added_lines = []
    additions = 0
    deletions = 0
    for line in diff_text.splitlines():
        if line.startswith("diff --git"):
            parts = line.split()
            if len(parts) >= 4:
                files.append(parts[3].removeprefix("b/"))
        elif line.startswith("+") and not line.startswith("+++"):
            additions += 1
            added_lines.append(line[1:].strip())
        elif line.startswith("-") and not line.startswith("---"):
            deletions += 1
    return files, added_lines, additions, deletions


def _extract_keywords(text: str) -> List[str]:
    tokens = re.findall(r"[a-zA-Z0-9_]+", text.lower())
    return [t for t in tokens if len(t) >= 3 and t not in STOPWORDS]


def analyze_pr_consistency(spec_text: str, diff_text: str) -> dict:
    requirements = parse_requirements(spec_text)
    files, added_lines, additions, deletions = parse_diff_stats(diff_text)
    diff_lower = "\n".join(added_lines).lower() if added_lines else diff_text.lower()
    files_joined = " ".join(files).lower()
    combined_diff = f"{files_joined}\n{diff_lower}"

    results: List[RequirementCheckResult] = []
    score_sum = 0.0
    covered_count = 0
    partial_count = 0
    missing_count = 0

    for req in requirements:
        keywords = _extract_keywords(req)
        distinct_kw = list(dict.fromkeys(keywords))[:8]
        matched_terms = []
        evidence_line = ""

        for kw in distinct_kw:
            synonyms = CONCEPT_SYNONYMS.get(kw, [kw])
            hit = next((syn for syn in synonyms if syn in combined_diff), None)
            if hit:
                matched_terms.append(kw)
                if not evidence_line:
                    for line in added_lines:
                        if hit in line.lower():
                            evidence_line = line[:110]
                            break

        ratio = len(matched_terms) / max(len(distinct_kw), 1)
        if ratio >= 0.45:
            status = "Covered"
            score_sum += 100.0
            covered_count += 1
            evidence = evidence_line or f"Matched code tokens: {', '.join(matched_terms[:4])}"
        elif ratio >= 0.20:
            status = "Partial"
            score_sum += 55.0
            partial_count += 1
            evidence = evidence_line or f"Partial signal found for: {', '.join(matched_terms[:3])}"
        else:
            status = "Missing"
            score_sum += 0.0
            missing_count += 1
            evidence = "No matching implementation tokens detected in added diff lines."

        results.append(
            RequirementCheckResult(
                requirement=req,
                status=status,
                confidence=round(min(0.96, max(0.35, 0.4 + ratio * 0.6)), 2),
                matched_terms=matched_terms,
                evidence=evidence,
            )
        )

    # Flag suspicious / unrequested changes (e.g. unrelated promo/banner/style edits)
    unrequested: List[str] = []
    spec_lower = spec_text.lower()
    for line in added_lines:
        low = line.lower()
        if any(tag in low for tag in ("unrelated", "promo", "banner", "hack", "todo:", "temp")):
            if not any(tag in spec_lower for tag in ("promo", "banner", "discount")):
                unrequested.append(f"Potentially out-of-scope change: `{line[:90]}`")
    for f in files:
        if any(tag in f.lower() for tag in ("promo", "theme", "legacy_tmp")) and "promo" not in spec_lower:
            unrequested.append(f"Modified file may fall outside ticket scope: `{f}`")

    match_score = int(round(score_sum / max(len(requirements), 1)))
    if unrequested:
        match_score = max(0, match_score - min(10, len(unrequested) * 5))

    if match_score >= 80 and missing_count == 0:
        verdict = "Aligned"
    elif match_score >= 55:
        verdict = "Needs Review"
    else:
        verdict = "Blocking Gaps"

    summary = (
        f"Analyzed {len(requirements)} requirements against {len(files) or 1} changed file(s) "
        f"(+{additions} / -{deletions} lines). Found {covered_count} covered, {partial_count} partial, "
        f"and {missing_count} missing requirement(s)."
    )

    return {
        "match_score": match_score,
        "verdict": verdict,
        "requirement_results": results,
        "unrequested_changes": list(dict.fromkeys(unrequested)),
        "summary": summary,
        "files_changed": len(files) if files else (1 if additions or deletions else 0),
        "additions": additions,
        "deletions": deletions,
    }
