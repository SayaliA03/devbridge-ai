import type {
  EvaluationResponse,
  GitHubPRFetchResponse,
  GlossaryEntry,
  OverviewResponse,
  PRCheck,
  RiskPredictResponse,
  RiskTicketItem,
  SearchResponse,
  Ticket,
  TicketAnalyzeResponse,
} from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

async function apiRequest<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {}),
    },
    cache: "no-store",
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const errData = await res.json();
      if (errData?.detail) message = errData.detail;
    } catch {
      // keep fallback message
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export const api = {
  baseUrl: API_BASE,
  health: () =>
    apiRequest<{ status: string; llm_mode: string; version: string }>("/api/health"),
  overview: () => apiRequest<OverviewResponse>("/api/overview"),
  listTickets: () => apiRequest<Ticket[]>("/api/tickets"),
  analyzeTicket: (body: {
    title: string;
    raw_text: string;
    duplicate_threshold?: number;
  }) =>
    apiRequest<TicketAnalyzeResponse>("/api/tickets/analyze", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  createTicket: (body: {
    title: string;
    raw_text: string;
    story_points: number;
    dependency_count: number;
    reviewer_load: number;
    pr_churn_lines: number;
    spec_revisions: number;
    cross_team_handoffs: number;
    has_unanswered_question: boolean;
    team?: string;
    sprint_name?: string;
  }) =>
    apiRequest<Ticket>("/api/tickets", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  listPRChecks: () => apiRequest<PRCheck[]>("/api/pr-checks"),
  analyzePR: (body: {
    ticket_key: string;
    pr_title: string;
    pr_url?: string;
    repo_name?: string;
    spec_text: string;
    diff_text: string;
    save_record?: boolean;
  }) =>
    apiRequest<PRCheck>("/api/pr-checks/analyze", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  fetchGitHubPR: (pr_url: string) =>
    apiRequest<GitHubPRFetchResponse>("/api/pr-checks/fetch-github", {
      method: "POST",
      body: JSON.stringify({ pr_url }),
    }),
  listRiskTickets: () => apiRequest<RiskTicketItem[]>("/api/risk/tickets"),
  predictRisk: (body: {
    story_points: number;
    dependency_count: number;
    reviewer_load: number;
    pr_churn_lines: number;
    spec_revisions: number;
    cross_team_handoffs: number;
    ambiguity_score: number;
    has_unanswered_question: boolean;
    is_cross_lingual: boolean;
  }) =>
    apiRequest<RiskPredictResponse>("/api/risk/predict", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  search: (body: { query: string; top_k?: number; source_filter?: string }) =>
    apiRequest<SearchResponse>("/api/search", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  listGlossary: () => apiRequest<GlossaryEntry[]>("/api/glossary"),
  addGlossary: (body: {
    jp_term: string;
    reading: string;
    en_term: string;
    category: string;
    context_note: string;
  }) =>
    apiRequest<GlossaryEntry>("/api/glossary", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  deleteGlossary: (id: number) =>
    apiRequest<{ deleted: number }>(`/api/glossary/${id}`, { method: "DELETE" }),
  evaluation: () => apiRequest<EvaluationResponse>("/api/evaluation"),
  retrain: () =>
    apiRequest<{ status: string }>("/api/evaluation/retrain", { method: "POST" }),
};
