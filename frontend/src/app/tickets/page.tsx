"use client";

import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  GitBranch,
  Plus,
  Send,
  Sparkles,
} from "lucide-react";
import { api } from "@/lib/api";
import type { Ticket, TicketAnalyzeResponse } from "@/lib/types";
import { TopBar } from "@/components/TopBar";
import { Badge } from "@/components/Badge";

const SAMPLE_JP_TITLE = "Payment retry race condition before Friday release";
const SAMPLE_JP_TEXT =
  "決済画面で二重送信が発生する可能性があるため、少し対応が難しいかもしれませんが今週中のリリース前に修正をご検討いただけますと幸いです。検証環境でリトライ時の排他制御とログ出力を必ず確認してください。";

export default function TicketsPage() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [selected, setSelected] = useState<Ticket | null>(null);
  const [title, setTitle] = useState(SAMPLE_JP_TITLE);
  const [rawText, setRawText] = useState(SAMPLE_JP_TEXT);
  const [storyPoints, setStoryPoints] = useState(5);
  const [hasQuestion, setHasQuestion] = useState(true);
  const [preview, setPreview] = useState<TicketAnalyzeResponse | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [statusMsg, setStatusMsg] = useState("");

  const loadTickets = async () => {
    try {
      const list = await api.listTickets();
      setTickets(list);
      if (list.length > 0 && !selected) {
        setSelected(list[0]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load tickets");
    }
  };

  useEffect(() => {
    loadTickets();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleAnalyze = async () => {
    setAnalyzing(true);
    setError("");
    setStatusMsg("");
    try {
      const res = await api.analyzeTicket({
        title: title.trim() || "Client Engineering Request",
        raw_text: rawText.trim(),
        duplicate_threshold: 0.22,
      });
      setPreview(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    setError("");
    setStatusMsg("");
    try {
      const created = await api.createTicket({
        title: title.trim(),
        raw_text: rawText.trim(),
        story_points: storyPoints,
        dependency_count: 2,
        reviewer_load: 0.65,
        pr_churn_lines: storyPoints * 55,
        spec_revisions: 2,
        cross_team_handoffs: 3,
        has_unanswered_question: hasQuestion,
      });
      setStatusMsg(`Saved ${created.ticket_key} into active sprint workspace.`);
      setSelected(created);
      await loadTickets();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save ticket");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <TopBar
        title="Ticket Intelligence Workbench"
        description="Translate Japanese business phrasing (Keigo) into direct English engineering briefs, uncover hidden urgency, and detect cross-lingual duplicate tickets."
      />

      {error && (
        <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}
      {statusMsg && (
        <div className="mb-4 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700">
          {statusMsg}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-5">
        <div className="card p-5 lg:col-span-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">
              Analyze Japanese or English Ticket
            </h2>
            <button
              type="button"
              onClick={() => {
                setTitle(SAMPLE_JP_TITLE);
                setRawText(SAMPLE_JP_TEXT);
                setPreview(null);
              }}
              className="text-xs font-medium text-indigo-600 hover:underline"
            >
              Load Polite Keigo Sample
            </button>
          </div>

          <div className="mt-4 space-y-3">
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-600">
                Ticket Title
              </label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="input-field"
                placeholder="e.g., Fix checkout idempotency bug"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-600">
                Raw Message / Requirement (Japanese or English)
              </label>
              <textarea
                rows={4}
                value={rawText}
                onChange={(e) => setRawText(e.target.value)}
                className="input-field resize-y"
                placeholder="Paste Japanese Jira ticket, Slack message, or English acceptance criteria..."
              />
            </div>

            <div className="flex flex-wrap items-center gap-4 pt-1">
              <div className="flex items-center gap-2">
                <label className="text-xs font-medium text-slate-600">
                  Story Points:
                </label>
                <select
                  value={storyPoints}
                  onChange={(e) => setStoryPoints(Number(e.target.value))}
                  className="rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs"
                >
                  {[1, 2, 3, 5, 8, 13].map((pt) => (
                    <option key={pt} value={pt}>
                      {pt} pts
                    </option>
                  ))}
                </select>
              </div>
              <label className="flex items-center gap-2 text-xs text-slate-600">
                <input
                  type="checkbox"
                  checked={hasQuestion}
                  onChange={(e) => setHasQuestion(e.target.checked)}
                  className="rounded border-slate-300 text-indigo-600"
                />
                Has unanswered clarification question
              </label>
            </div>

            <div className="flex flex-wrap gap-2.5 pt-2">
              <button
                type="button"
                onClick={handleAnalyze}
                disabled={analyzing || !rawText.trim()}
                className="btn-primary"
              >
                <Sparkles className="h-4 w-4" />
                {analyzing ? "Analyzing..." : "Extract Brief & Nuance"}
              </button>
              <button
                type="button"
                onClick={handleSave}
                disabled={saving || !rawText.trim() || !title.trim()}
                className="btn-secondary"
              >
                <Plus className="h-4 w-4" />
                {saving ? "Saving..." : "Save to Sprint"}
              </button>
            </div>
          </div>

          {preview && (
            <div className="mt-6 space-y-4 rounded-xl border border-indigo-100 bg-indigo-50/40 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Badge
                    label={preview.source_lang.toUpperCase()}
                    tone={preview.source_lang}
                  />
                  <Badge
                    label={`${preview.implied_urgency} Urgency (${preview.urgency_score}/100)`}
                    tone={preview.implied_urgency}
                  />
                  <span className="rounded-md bg-white px-2 py-0.5 text-xs font-medium text-slate-600 ring-1 ring-slate-200">
                    Ambiguity: {preview.ambiguity_score}/100
                  </span>
                </div>
                <span className="font-mono text-[11px] text-slate-500">
                  {preview.analysis_mode}
                </span>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                  English Engineering Brief
                </p>
                <p className="mt-1 text-sm text-slate-800">
                  {preview.english_summary}
                </p>
              </div>

              {preview.keigo_signals.length > 0 && (
                <div className="rounded-lg border border-amber-200 bg-amber-50 p-3">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-amber-800">
                    <AlertTriangle className="h-3.5 w-3.5" />
                    <span>Keigo / Indirect Nuance Detected</span>
                  </div>
                  <ul className="mt-1.5 space-y-1 text-xs text-amber-900">
                    {preview.keigo_signals.map((s) => (
                      <li key={s}>• {s}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Extracted Acceptance Criteria
                </p>
                <ul className="mt-1.5 space-y-1 text-sm text-slate-700">
                  {preview.acceptance_criteria.map((c) => (
                    <li key={c} className="flex items-start gap-2">
                      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                      <span>{c}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {preview.matched_glossary.length > 0 && (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Matched JP ↔ EN Technical Terms
                  </p>
                  <div className="mt-1.5 flex flex-wrap gap-1.5">
                    {preview.matched_glossary.map((g) => (
                      <span
                        key={g.jp_term}
                        className="rounded-md bg-white px-2.5 py-1 text-xs text-slate-700 ring-1 ring-slate-200"
                      >
                        <span className="font-medium text-indigo-700">
                          {g.jp_term}
                        </span>{" "}
                        → {g.en_term}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="rounded-lg border border-slate-200 bg-white p-3">
                <p className="flex items-center gap-1.5 text-xs font-semibold text-slate-700">
                  <Send className="h-3.5 w-3.5 text-indigo-600" />
                  Recommended Next Action
                </p>
                <p className="mt-1 text-xs text-slate-600">
                  {preview.action_recommendation}
                </p>
              </div>

              {preview.duplicates.length > 0 && (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Potential Cross-Lingual Duplicates
                  </p>
                  <div className="mt-1.5 space-y-1.5">
                    {preview.duplicates.map((d) => (
                      <div
                        key={d.ticket_key}
                        className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs"
                      >
                        <div className="min-w-0 truncate">
                          <span className="font-mono font-semibold text-indigo-600">
                            {d.ticket_key}
                          </span>{" "}
                          <span className="text-slate-700">{d.title}</span>
                        </div>
                        <span className="ml-2 shrink-0 rounded bg-indigo-50 px-2 py-0.5 font-mono font-medium text-indigo-700">
                          {(d.similarity * 100).toFixed(0)}% match
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="space-y-4 lg:col-span-2">
          <div className="card overflow-hidden">
            <div className="border-b border-slate-100 px-4 py-3.5">
              <h2 className="text-sm font-semibold text-slate-900">
                Active Sprint Backlog ({tickets.length})
              </h2>
            </div>
            <div className="max-h-[420px] divide-y divide-slate-100 overflow-y-auto">
              {tickets.map((t) => {
                const isActive = selected?.ticket_key === t.ticket_key;
                return (
                  <button
                    key={t.ticket_key}
                    type="button"
                    onClick={() => setSelected(t)}
                    className={`w-full px-4 py-3 text-left transition ${
                      isActive ? "bg-indigo-50/70" : "hover:bg-slate-50"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-1.5">
                        <span className="font-mono text-xs font-semibold text-slate-700">
                          {t.ticket_key}
                        </span>
                        <Badge
                          label={t.source_lang.toUpperCase()}
                          tone={t.source_lang}
                        />
                      </div>
                      <Badge label={t.implied_urgency} />
                    </div>
                    <p className="mt-1 line-clamp-1 text-sm font-medium text-slate-800">
                      {t.title}
                    </p>
                  </button>
                );
              })}
            </div>
          </div>

          {selected && (
            <div className="card p-4">
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs font-semibold text-indigo-600">
                  {selected.ticket_key} · {selected.team}
                </span>
                <Badge
                  label={`${selected.risk_level} Risk`}
                  tone={selected.risk_level}
                />
              </div>
              <h3 className="mt-1.5 text-sm font-semibold text-slate-900">
                {selected.title}
              </h3>
              <p className="mt-2 rounded-lg bg-slate-50 p-2.5 text-xs text-slate-600">
                {selected.raw_text}
              </p>
              <p className="mt-2.5 text-xs font-medium text-slate-500">
                English Brief
              </p>
              <p className="mt-0.5 text-xs text-slate-700">
                {selected.english_summary}
              </p>
              {selected.duplicates.length > 0 && (
                <div className="mt-3 border-t border-slate-100 pt-2.5">
                  <p className="flex items-center gap-1 text-[11px] font-semibold text-slate-500">
                    <GitBranch className="h-3 w-3" />
                    Related / Duplicate Candidates
                  </p>
                  <div className="mt-1 space-y-1">
                    {selected.duplicates.map((d) => (
                      <p key={d.ticket_key} className="text-xs text-slate-600">
                        <span className="font-mono font-semibold text-indigo-600">
                          {d.ticket_key}
                        </span>{" "}
                        ({(d.similarity * 100).toFixed(0)}%) — {d.title}
                      </p>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
