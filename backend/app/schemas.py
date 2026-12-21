from typing import List, Optional
from pydantic import BaseModel, Field


class GlossaryMatch(BaseModel):
    jp_term: str
    en_term: str
    category: str
    reading: str = ""
    context_note: str = ""


class DuplicateCandidate(BaseModel):
    ticket_key: str
    title: str
    source_lang: str
    similarity: float
    implied_urgency: str
    status: str


class TicketBase(BaseModel):
    ticket_key: Optional[str] = None
    title: str = Field(..., min_length=3, max_length=200)
    raw_text: str = Field(..., min_length=5)
    story_points: int = Field(default=3, ge=1, le=21)
    dependency_count: int = Field(default=1, ge=0, le=15)
    reviewer_load: float = Field(default=0.5, ge=0.0, le=1.0)
    pr_churn_lines: int = Field(default=120, ge=0, le=10000)
    spec_revisions: int = Field(default=1, ge=0, le=20)
    cross_team_handoffs: int = Field(default=2, ge=0, le=10)
    has_unanswered_question: bool = False
    status: str = "In Review"
    team: str = "Tokyo-Pune Core"
    sprint_name: str = "Sprint 24"


class TicketAnalyzeRequest(BaseModel):
    title: str = Field(default="Ad-hoc Client Request", max_length=200)
    raw_text: str = Field(..., min_length=5)
    duplicate_threshold: float = Field(default=0.35, ge=0.1, le=0.95)


class TicketAnalyzeResponse(BaseModel):
    source_lang: str
    english_summary: str
    implied_urgency: str
    urgency_score: int
    ambiguity_score: int
    keigo_signals: List[str]
    acceptance_criteria: List[str]
    matched_glossary: List[GlossaryMatch]
    action_recommendation: str
    duplicates: List[DuplicateCandidate]
    analysis_mode: str = "hybrid-local"


class TicketResponse(BaseModel):
    id: int
    ticket_key: str
    title: str
    source_lang: str
    raw_text: str
    english_summary: str
    implied_urgency: str
    urgency_score: int
    ambiguity_score: int
    keigo_signals: List[str]
    acceptance_criteria: List[str]
    matched_glossary: List[GlossaryMatch]
    story_points: int
    dependency_count: int
    reviewer_load: float
    pr_churn_lines: int
    spec_revisions: int
    cross_team_handoffs: int
    has_unanswered_question: bool
    delay_probability: float
    risk_level: str
    status: str
    team: str
    sprint_name: str
    created_at: str
    duplicates: List[DuplicateCandidate] = Field(default_factory=list)


class RequirementCheckResult(BaseModel):
    requirement: str
    status: str  # Covered | Partial | Missing
    confidence: float
    matched_terms: List[str]
    evidence: str


class PRCheckRequest(BaseModel):
    ticket_key: str = Field(default="DB-CUSTOM")
    pr_title: str = Field(..., min_length=3, max_length=200)
    pr_url: str = ""
    repo_name: str = "devbridge/payments-platform"
    spec_text: str = Field(..., min_length=10)
    diff_text: str = Field(..., min_length=10)
    save_record: bool = True


class GitHubPRFetchRequest(BaseModel):
    pr_url: str = Field(..., min_length=10)


class GitHubPRFetchResponse(BaseModel):
    pr_title: str
    pr_url: str
    repo_name: str
    body: str
    diff_text: str
    files_changed: int
    additions: int
    deletions: int


class PRCheckResponse(BaseModel):
    id: Optional[int] = None
    ticket_key: str
    pr_title: str
    pr_url: str
    repo_name: str
    spec_text: str
    diff_text: str
    match_score: int
    verdict: str  # Aligned | Needs Review | Blocking Gaps
    requirement_results: List[RequirementCheckResult]
    unrequested_changes: List[str]
    summary: str
    files_changed: int
    additions: int
    deletions: int
    created_at: str


class FeatureContribution(BaseModel):
    feature: str
    label: str
    value: float
    impact: float
    direction: str  # increases_risk | reduces_risk


class RiskPredictRequest(BaseModel):
    story_points: int = Field(..., ge=1, le=21)
    dependency_count: int = Field(..., ge=0, le=15)
    reviewer_load: float = Field(..., ge=0.0, le=1.0)
    pr_churn_lines: int = Field(..., ge=0, le=10000)
    spec_revisions: int = Field(..., ge=0, le=20)
    cross_team_handoffs: int = Field(..., ge=0, le=10)
    ambiguity_score: int = Field(..., ge=0, le=100)
    has_unanswered_question: bool = False
    is_cross_lingual: bool = True


class RiskPredictResponse(BaseModel):
    delay_probability: float
    risk_level: str
    model_name: str
    contributions: List[FeatureContribution]
    recommendations: List[str]


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=2)
    top_k: int = Field(default=6, ge=1, le=20)
    source_filter: str = "all"  # all | jp | en


class SearchResultItem(BaseModel):
    doc_type: str  # ticket | pr_check | glossary
    ref_id: str
    title: str
    source_lang: str
    snippet: str
    score: float
    meta: dict


class SearchResponse(BaseModel):
    query: str
    expanded_terms: List[str]
    results: List[SearchResultItem]
    total_indexed: int


class GlossaryCreate(BaseModel):
    jp_term: str = Field(..., min_length=1, max_length=80)
    reading: str = ""
    en_term: str = Field(..., min_length=1, max_length=120)
    category: str = "Engineering"
    context_note: str = ""


class GlossaryEntry(GlossaryCreate):
    id: int
    created_at: str


class OverviewResponse(BaseModel):
    total_tickets: int
    high_risk_tickets: int
    avg_alignment_score: float
    avg_ambiguity_score: float
    glossary_terms_count: int
    pr_checks_count: int
    jp_tickets_count: int
    en_tickets_count: int
    sprint_health_score: int
    alignment_trend: List[dict]
    urgency_breakdown: List[dict]
    risk_distribution: List[dict]
    recent_tickets: List[dict]
    recent_pr_checks: List[dict]
    top_model_auc: float
