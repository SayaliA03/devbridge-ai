export interface GlossaryMatch {
  jp_term: string;
  en_term: string;
  category: string;
  reading: string;
  context_note: string;
}

export interface DuplicateCandidate {
  ticket_key: string;
  title: string;
  source_lang: string;
  similarity: number;
  implied_urgency: string;
  status: string;
}

export interface Ticket {
  id: number;
  ticket_key: string;
  title: string;
  source_lang: "jp" | "en" | string;
  raw_text: string;
  english_summary: string;
  implied_urgency: "Critical" | "High" | "Medium" | "Low" | string;
  urgency_score: number;
  ambiguity_score: number;
  keigo_signals: string[];
  acceptance_criteria: string[];
  matched_glossary: GlossaryMatch[];
  story_points: number;
  dependency_count: number;
  reviewer_load: number;
  pr_churn_lines: number;
  spec_revisions: number;
  cross_team_handoffs: number;
  has_unanswered_question: boolean;
  delay_probability: number;
  risk_level: "Critical" | "High" | "Medium" | "Low" | string;
  status: string;
  team: string;
  sprint_name: string;
  created_at: string;
  duplicates: DuplicateCandidate[];
}

export interface TicketAnalyzeResponse {
  source_lang: string;
  english_summary: string;
  implied_urgency: string;
  urgency_score: number;
  ambiguity_score: number;
  keigo_signals: string[];
  acceptance_criteria: string[];
  matched_glossary: GlossaryMatch[];
  action_recommendation: string;
  duplicates: DuplicateCandidate[];
  analysis_mode: string;
}

export interface RequirementCheckResult {
  requirement: string;
  status: "Covered" | "Partial" | "Missing" | string;
  confidence: number;
  matched_terms: string[];
  evidence: string;
}

export interface PRCheck {
  id?: number | null;
  ticket_key: string;
  pr_title: string;
  pr_url: string;
  repo_name: string;
  spec_text: string;
  diff_text: string;
  match_score: number;
  verdict: "Aligned" | "Needs Review" | "Blocking Gaps" | string;
  requirement_results: RequirementCheckResult[];
  unrequested_changes: string[];
  summary: string;
  files_changed: number;
  additions: number;
  deletions: number;
  created_at: string;
}

export interface GitHubPRFetchResponse {
  pr_title: string;
  pr_url: string;
  repo_name: string;
  body: string;
  diff_text: string;
  files_changed: number;
  additions: number;
  deletions: number;
}

export interface FeatureContribution {
  feature: string;
  label: string;
  value: number;
  impact: number;
  direction: "increases_risk" | "reduces_risk" | string;
}

export interface RiskPredictResponse {
  delay_probability: number;
  risk_level: string;
  model_name: string;
  contributions: FeatureContribution[];
  recommendations: string[];
}

export interface RiskTicketItem {
  ticket_key: string;
  title: string;
  source_lang: string;
  status: string;
  team: string;
  story_points: number;
  dependency_count: number;
  reviewer_load: number;
  pr_churn_lines: number;
  spec_revisions: number;
  cross_team_handoffs: number;
  ambiguity_score: number;
  has_unanswered_question: boolean;
  delay_probability: number;
  risk_level: string;
  model_name: string;
  contributions: FeatureContribution[];
  recommendations: string[];
}

export interface SearchResultItem {
  doc_type: "ticket" | "pr_check" | "glossary" | string;
  ref_id: string;
  title: string;
  source_lang: string;
  snippet: string;
  score: number;
  meta: Record<string, string | number>;
}

export interface SearchResponse {
  query: string;
  expanded_terms: string[];
  results: SearchResultItem[];
  total_indexed: number;
}

export interface GlossaryEntry {
  id: number;
  jp_term: string;
  reading: string;
  en_term: string;
  category: string;
  context_note: string;
  created_at: string;
}

export interface OverviewResponse {
  total_tickets: number;
  high_risk_tickets: number;
  avg_alignment_score: number;
  avg_ambiguity_score: number;
  glossary_terms_count: number;
  pr_checks_count: number;
  jp_tickets_count: number;
  en_tickets_count: number;
  sprint_health_score: number;
  alignment_trend: { sprint: string; alignment: number; reworkRate: number }[];
  urgency_breakdown: { name: string; value: number }[];
  risk_distribution: { name: string; value: number }[];
  recent_tickets: {
    ticket_key: string;
    title: string;
    source_lang: string;
    implied_urgency: string;
    risk_level: string;
    delay_probability: number;
    status: string;
  }[];
  recent_pr_checks: {
    id: number;
    ticket_key: string;
    pr_title: string;
    repo_name: string;
    match_score: number;
    verdict: string;
  }[];
  top_model_auc: number;
}

export interface EvaluationResponse {
  ml_risk_model: {
    dataset_size: number;
    train_size: number;
    test_size: number;
    positive_rate: number;
    best_model: string;
    best_roc_auc: number;
    confusion_matrix: number[][];
    model_comparison: {
      model_name: string;
      roc_auc: number;
      accuracy: number;
      precision: number;
      recall: number;
      f1_score: number;
    }[];
    feature_importances: {
      feature: string;
      label: string;
      importance: number;
    }[];
  };
  cross_lingual_retrieval: {
    queries_evaluated: number;
    baseline_recall_at_3: number;
    hybrid_recall_at_3: number;
    baseline_mrr: number;
    hybrid_mrr: number;
  };
}
