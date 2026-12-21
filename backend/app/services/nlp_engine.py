"""Cross-lingual Japanese/English engineering NLP & Keigo nuance analyzer."""

import re
from typing import List, Tuple
import httpx
from app.config import GEMINI_API_KEY
from app.schemas import GlossaryMatch

JP_CHAR_PATTERN = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff]")

# High-signal Japanese business/Keigo patterns that hide urgency or blockers
KEIGO_SIGNALS = [
    {
        "pattern": "少し対応が難しいかもしれません",
        "label": "Indirect blocker signal (lit. 'might be slightly difficult' → high feasibility risk)",
        "urgency_delta": 22,
        "ambiguity_delta": 18,
    },
    {
        "pattern": "ご検討いただけますと幸いです",
        "label": "Polite action request (softened deadline expectation)",
        "urgency_delta": 14,
        "ambiguity_delta": 10,
    },
    {
        "pattern": "ご確認いただけますでしょうか",
        "label": "Polite confirmation request (requires explicit engineering response)",
        "urgency_delta": 10,
        "ambiguity_delta": 12,
    },
    {
        "pattern": "本日中",
        "label": "Hard same-day deadline detected",
        "urgency_delta": 32,
        "ambiguity_delta": -4,
    },
    {
        "pattern": "早急に",
        "label": "Explicit urgent escalation ('immediately / urgently')",
        "urgency_delta": 28,
        "ambiguity_delta": -2,
    },
    {
        "pattern": "重大なリスク",
        "label": "Critical business/security risk explicitly raised",
        "urgency_delta": 30,
        "ambiguity_delta": -4,
    },
    {
        "pattern": "今週中",
        "label": "End-of-week release deadline detected",
        "urgency_delta": 18,
        "ambiguity_delta": 4,
    },
    {
        "pattern": "納期が月末",
        "label": "Month-end client delivery deadline approaching",
        "urgency_delta": 20,
        "ambiguity_delta": 6,
    },
    {
        "pattern": "お手数ですが",
        "label": "Polite escalation phrasing (signals expected prioritization)",
        "urgency_delta": 8,
        "ambiguity_delta": 6,
    },
    {
        "pattern": "可能であれば",
        "label": "Hedged priority ('if possible' — clarify whether must-have or stretch)",
        "urgency_delta": 6,
        "ambiguity_delta": 16,
    },
    {
        "pattern": "大きな問題ではないかもしれませんが",
        "label": "Downplayed risk phrasing (verify hidden edge cases before deferring)",
        "urgency_delta": 10,
        "ambiguity_delta": 15,
    },
    {
        "pattern": "必ず確認",
        "label": "Mandatory verification gate before release",
        "urgency_delta": 16,
        "ambiguity_delta": -2,
    },
    {
        "pattern": "懸念点があればお早めに",
        "label": "Early risk escalation requested by stakeholder",
        "urgency_delta": 14,
        "ambiguity_delta": 8,
    },
]

EN_URGENCY_KEYWORDS = {
    "critical": 26,
    "outage": 28,
    "vulnerability": 26,
    "security": 18,
    "production": 16,
    "blocker": 24,
    "urgent": 24,
    "asap": 22,
    "cascading": 18,
    "duplicate": 14,
    "double": 14,
    "timeout": 12,
    "encrypt": 10,
}

EN_AMBIGUITY_MARKERS = [
    "maybe",
    "might",
    "tbd",
    "clarify",
    "if possible",
    "later",
    "somewhere",
    "as needed",
    "etc",
]


def detect_language(text: str) -> str:
    jp_count = len(JP_CHAR_PATTERN.findall(text))
    if jp_count >= 4:
        return "jp"
    return "en"


def match_glossary_terms(text: str, glossary_rows: List[dict]) -> List[GlossaryMatch]:
    lowered = text.lower()
    matches: List[GlossaryMatch] = []
    seen = set()
    for row in glossary_rows:
        jp_term = row["jp_term"]
        en_term = row["en_term"]
        if (jp_term in text or en_term.lower() in lowered) and jp_term not in seen:
            seen.add(jp_term)
            matches.append(
                GlossaryMatch(
                    jp_term=jp_term,
                    en_term=en_term,
                    category=row.get("category", "Engineering"),
                    reading=row.get("reading", ""),
                    context_note=row.get("context_note", ""),
                )
            )
    return matches


def extract_acceptance_criteria(text: str, matched_glossary: List[GlossaryMatch], source_lang: str) -> List[str]:
    bullet_lines = []
    for line in text.splitlines():
        cleaned = line.strip()
        if cleaned.startswith(("-", "*", "•")) and len(cleaned) > 6:
            bullet_lines.append(cleaned.lstrip("-*• ").strip())

    if bullet_lines:
        return bullet_lines[:6]

    criteria: List[str] = []
    en_terms = [g.en_term for g in matched_glossary]

    if source_lang == "jp":
        if "payment settlement" in en_terms or "duplicate submission" in en_terms:
            criteria.append("Enforce idempotency protection to prevent duplicate payment settlement requests.")
        if "concurrency lock" in en_terms or "retry logic" in en_terms:
            criteria.append("Implement concurrency lock and safe retry logic for concurrent network calls.")
        if "authorization" in en_terms or "authentication" in en_terms:
            criteria.append("Verify RBAC authorization and authentication token checks across protected endpoints.")
        if "encryption" in en_terms:
            criteria.append("Confirm sensitive PII and tokens are encrypted at rest and during export/storage.")
        if "audit logging" in en_terms:
            criteria.append("Emit structured audit logging with actor, timestamp, and event outcome.")
        if "cache" in en_terms or "performance degradation" in en_terms:
            criteria.append("Optimize query path (indexing/caching) and benchmark latency against SLA targets.")
        if "monitoring" in en_terms or "preventive action" in en_terms:
            criteria.append("Add automated monitoring alert thresholds and document preventive runbook steps.")
        if "staging environment" in en_terms:
            criteria.append("Validate full fix and regression test suite inside staging environment prior to release.")
        if "rollback" in en_terms:
            criteria.append("Prepare verified rollback plan/patch before deploying to production environment.")
        if "specification" in en_terms:
            criteria.append("Confirm edge-case specification decision with Tokyo product owner before estimation.")
        if not criteria:
            criteria.append("Confirm exact functional scope, edge cases, and target release date with requester.")
            criteria.append("Add automated unit and integration tests covering the updated workflow.")
    else:
        sentences = [s.strip() for s in re.split(r"[.\n]+", text) if len(s.strip()) > 18]
        for s in sentences[:4]:
            criteria.append(s)
        if not criteria:
            criteria.append("Implement requested change and add regression test coverage.")

    return criteria[:5]


def _score_to_urgency(score: int) -> str:
    if score >= 80:
        return "Critical"
    if score >= 60:
        return "High"
    if score >= 38:
        return "Medium"
    return "Low"


def _build_english_summary(
    title: str,
    raw_text: str,
    source_lang: str,
    matched_glossary: List[GlossaryMatch],
    urgency: str,
    keigo_signals: List[str],
) -> str:
    if source_lang == "en":
        first_line = raw_text.splitlines()[0].strip()
        summary = first_line[:220]
        if len(first_line) > 220:
            summary += "..."
        return summary

    en_terms = [g.en_term for g in matched_glossary]
    terms_phrase = ", ".join(en_terms[:5]) if en_terms else "core engineering workflow"
    tone_note = (
        " Stakeholder phrasing contains indirect/polite signals indicating elevated delivery pressure."
        if keigo_signals
        else ""
    )
    return (
        f"[{urgency} Priority] {title}. Key technical areas translated from Japanese request: "
        f"{terms_phrase}.{tone_note}"
    )


def _action_recommendation(urgency: str, ambiguity_score: int, source_lang: str) -> str:
    if urgency == "Critical":
        return "Escalate immediately to tech lead & security owner; assign dedicated reviewer and verify rollback plan."
    if urgency == "High" and ambiguity_score >= 45:
        return "Hold 15-minute alignment sync with Tokyo PM to freeze acceptance criteria before sprint commit."
    if source_lang == "jp" and ambiguity_score >= 55:
        return "Clarify implicit requirements and confirm whether request is P0 blocker or stretch goal."
    if urgency == "High":
        return "Prioritize in active sprint and run automated Spec-to-PR consistency check before merge."
    return "Proceed with standard sprint workflow and attach concise English acceptance criteria to PR."


async def _try_gemini_summary(raw_text: str, title: str, glossary_terms: List[GlossaryMatch]) -> str:
    if not GEMINI_API_KEY:
        return ""
    glossary_hint = ", ".join(f"{g.jp_term}={g.en_term}" for g in glossary_terms[:10])
    prompt = (
        "You are DevBridge AI, translating Japanese IT engineering tickets into concise, direct English "
        "briefs for global developers. Preserve true urgency even when polite Japanese (Keigo) is used. "
        f"Title: {title}\nGlossary: {glossary_hint}\nTicket:\n{raw_text}\n"
        "Respond with a single crisp 2-sentence English engineering summary."
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.post(url, json={"contents": [{"parts": [{"text": prompt}]}]})
            if resp.status_code == 200:
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                return text
    except Exception:
        return ""
    return ""


def analyze_ticket_sync(title: str, raw_text: str, glossary_rows: List[dict]) -> dict:
    source_lang = detect_language(raw_text)
    matched_glossary = match_glossary_terms(raw_text, glossary_rows)

    base_urgency = 30
    base_ambiguity = 22 if source_lang == "en" else 34
    keigo_signals: List[str] = []

    if source_lang == "jp":
        for sig in KEIGO_SIGNALS:
            if sig["pattern"] in raw_text:
                keigo_signals.append(sig["label"])
                base_urgency += sig["urgency_delta"]
                base_ambiguity += sig["ambiguity_delta"]
        # Additional domain severity terms
        for term in ("障害", "本番環境", "不具合", "二重送信", "権限"):
            if term in raw_text:
                base_urgency += 10
        if "？" in raw_text or "?" in raw_text:
            base_ambiguity += 8
    else:
        lowered = raw_text.lower()
        for kw, delta in EN_URGENCY_KEYWORDS.items():
            if kw in lowered:
                base_urgency += delta // 2
        for marker in EN_AMBIGUITY_MARKERS:
            if marker in lowered:
                base_ambiguity += 12
        if "acceptance criteria" in lowered:
            base_ambiguity -= 12

    urgency_score = max(12, min(98, base_urgency))
    ambiguity_score = max(10, min(92, base_ambiguity))
    implied_urgency = _score_to_urgency(urgency_score)
    acceptance_criteria = extract_acceptance_criteria(raw_text, matched_glossary, source_lang)
    english_summary = _build_english_summary(
        title, raw_text, source_lang, matched_glossary, implied_urgency, keigo_signals
    )
    recommendation = _action_recommendation(implied_urgency, ambiguity_score, source_lang)

    return {
        "source_lang": source_lang,
        "english_summary": english_summary,
        "implied_urgency": implied_urgency,
        "urgency_score": urgency_score,
        "ambiguity_score": ambiguity_score,
        "keigo_signals": keigo_signals,
        "acceptance_criteria": acceptance_criteria,
        "matched_glossary": matched_glossary,
        "action_recommendation": recommendation,
        "analysis_mode": "hybrid-local",
    }


def expand_text_with_glossary(text: str, glossary_rows: List[dict]) -> Tuple[str, List[str]]:
    """Build cross-lingual normalized representation so JP and EN tickets align in vector space."""
    additions: List[str] = []
    lowered = text.lower()
    for row in glossary_rows:
        jp = row["jp_term"]
        en = row["en_term"]
        if jp in text:
            additions.append(en)
        elif en.lower() in lowered:
            additions.append(en)
            additions.append(jp)
    expanded = f"{text} {' '.join(additions)}".strip()
    return expanded, list(dict.fromkeys(additions))
