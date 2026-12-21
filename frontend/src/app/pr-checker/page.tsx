"use client";

import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  ExternalLink,
  GitPullRequest,
  XCircle,
} from "lucide-react";
import { api } from "@/lib/api";
import type { PRCheck } from "@/lib/types";
import { TopBar } from "@/components/TopBar";
import { Badge } from "@/components/Badge";

const DEFAULT_SPEC = `- Enforce idempotency key header with concurrency lock on checkout endpoint
- Return cached payment settlement response on duplicate submission
- Emit structured audit logging when duplicate request is blocked
- Add retry logic timeout handling and staging integration tests`;

const DEFAULT_DIFF = `diff --git a/src/payments/checkout.py b/src/payments/checkout.py
--- a/src/payments/checkout.py
+++ b/src/payments/checkout.py
@@ -18,6 +18,16 @@ def process_checkout(request, db, redis_client):
+    idempotency_key = request.headers.get("Idempotency-Key")
+    if not idempotency_key:
+        raise HTTPException(status_code=400, detail="Missing Idempotency-Key")
+    lock_key = f"checkout:lock:{idempotency_key}"
+    acquired = redis_client.set(lock_key, "1", nx=True, ex=30)
+    if not acquired:
+        cached = redis_client.get(f"checkout:resp:{idempotency_key}")
+        if cached:
+            return JSONResponse(status_code=200, content=json.loads(cached))
+        raise HTTPException(status_code=409, detail="Duplicate submission")
diff --git a/src/payments/promo.py b/src/payments/promo.py
--- a/src/payments/promo.py
+++ b/src/payments/promo.py
+    # Unrelated tweak to holiday promo banner discount
+    if code == "WINTER26":
+        return amount * 0.90`;

export default function PRCheckerPage() {
  const [history, setHistory] = useState<PRCheck[]>([]);
  const [ticketKey, setTicketKey] = useState("DB-101");
  const [prTitle, setPrTitle] = useState(
    "feat(payments): enforce idempotency key on checkout API"
  );
  const [githubUrl, setGithubUrl] = useState("");
  const [specText, setSpecText] = useState(DEFAULT_SPEC);
  const [diffText, setDiffText] = useState(DEFAULT_DIFF);
  const [result, setResult] = useState<PRCheck | null>(null);
  const [running, setRunning] = useState(false);
  const [fetching, setFetching] = useState(false);
  const [error, setError] = useState("");

  const loadHistory = async () => {
    try {
      const items = await api.listPRChecks();
      setHistory(items);
      if (items.length > 0 && !result) {
        setResult(items[0]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load PR checks");
    }
  };

  useEffect(() => {
    loadHistory();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleFetchGitHub = async () => {
    if (!githubUrl.trim()) return;
    setFetching(true);
    setError("");
    try {
      const pr = await api.fetchGitHubPR(githubUrl.trim());
      setPrTitle(pr.pr_title);
      setDiffText(pr.diff_text);
      if (pr.body && pr.body.length > 20) {
        setSpecText(pr.body.slice(0, 1200));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not fetch GitHub PR");
    } finally {
      setFetching(false);
    }
  };

  const handleRunCheck = async () => {
    setRunning(true);
    setError("");
    try {
      const res = await api.analyzePR({
        ticket_key: ticketKey.trim() || "DB-CUSTOM",
        pr_title: prTitle.trim(),
        pr_url: githubUrl.trim(),
        spec_text: specText,
        diff_text: diffText,
        save_record: true,
      });
      setResult(res);
      await loadHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : "PR verification failed");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div>
      <TopBar
        title="Spec-to-PR Consistency Checker"
        description="Verify whether a GitHub Pull Request diff actually fulfills every acceptance criterion — catch missing edge cases and out-of-scope edits before merge."
      />

      {error && (
        <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      <div className="card mb-6 p-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex-1">
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Optional: Import Live Public GitHub PR URL
            </label>
            <input
              type="url"
              value={githubUrl}
              onChange={(e) => setGithubUrl(e.target.value)}
              placeholder="https://github.com/fastapi/fastapi/pull/12345"
              className="input-field"
            />
          </div>
          <button
            type="button"
            onClick={handleFetchGitHub}
            disabled={fetching || !githubUrl.trim()}
            className="btn-secondary"
          >
            <ExternalLink className="h-4 w-4" />
            {fetching ? "Fetching Diff..." : "Fetch from GitHub"}
          </button>
        </div>

        <div className="mt-4 grid gap-3 sm:grid-cols-4">
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Ticket Key
            </label>
            <input
              type="text"
              value={ticketKey}
              onChange={(e) => setTicketKey(e.target.value)}
              className="input-field font-mono"
            />
          </div>
          <div className="sm:col-span-3">
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Pull Request Title
            </label>
            <input
              type="text"
              value={prTitle}
              onChange={(e) => setPrTitle(e.target.value)}
              className="input-field"
            />
          </div>
        </div>

        <div className="mt-4 grid gap-4 lg:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Acceptance Criteria / Spec (One requirement per line)
            </label>
            <textarea
              rows={8}
              value={specText}
              onChange={(e) => setSpecText(e.target.value)}
              className="input-field font-mono text-xs"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Unified Git Diff
            </label>
            <textarea
              rows={8}
              value={diffText}
              onChange={(e) => setDiffText(e.target.value)}
              className="input-field font-mono text-xs"
            />
          </div>
        </div>

        <div className="mt-4 flex justify-end">
          <button
            type="button"
            onClick={handleRunCheck}
            disabled={running}
            className="btn-primary"
          >
            <GitPullRequest className="h-4 w-4" />
            {running ? "Verifying PR..." : "Run Spec-to-PR Verification"}
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-4 lg:col-span-2">
          {result && (
            <div className="card p-5">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-semibold text-indigo-600">
                      {result.ticket_key}
                    </span>
                    <Badge label={result.verdict} />
                  </div>
                  <h2 className="mt-1 text-base font-semibold text-slate-900">
                    {result.pr_title}
                  </h2>
                  <p className="mt-0.5 text-xs text-slate-500">{result.summary}</p>
                </div>
                <div className="text-right">
                  <p className="text-3xl font-bold tracking-tight text-slate-900">
                    {result.match_score}%
                  </p>
                  <p className="text-[11px] font-medium uppercase tracking-wide text-slate-500">
                    Match Score
                  </p>
                </div>
              </div>

              <div className="mt-4 space-y-3">
                {result.requirement_results.map((req) => (
                  <div
                    key={req.requirement}
                    className="rounded-lg border border-slate-200 bg-slate-50/50 p-3.5"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex items-start gap-2.5">
                        {req.status === "Covered" ? (
                          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                        ) : req.status === "Partial" ? (
                          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-500" />
                        ) : (
                          <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-500" />
                        )}
                        <div>
                          <p className="text-sm font-medium text-slate-800">
                            {req.requirement}
                          </p>
                          <p className="mt-1 font-mono text-[11px] text-slate-500">
                            {req.evidence}
                          </p>
                        </div>
                      </div>
                      <Badge label={req.status} />
                    </div>
                  </div>
                ))}
              </div>

              {result.unrequested_changes.length > 0 && (
                <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-3.5">
                  <p className="flex items-center gap-1.5 text-xs font-semibold text-amber-800">
                    <AlertTriangle className="h-4 w-4" />
                    Out-of-Scope / Unrequested Changes Flagged
                  </p>
                  <ul className="mt-1.5 space-y-1 text-xs text-amber-900">
                    {result.unrequested_changes.map((u) => (
                      <li key={u}>• {u}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="card overflow-hidden">
          <div className="border-b border-slate-100 px-4 py-3.5">
            <h2 className="text-sm font-semibold text-slate-900">
              Verification History ({history.length})
            </h2>
          </div>
          <div className="max-h-[460px] divide-y divide-slate-100 overflow-y-auto">
            {history.map((item) => (
              <button
                key={`${item.id}-${item.ticket_key}`}
                type="button"
                onClick={() => setResult(item)}
                className={`w-full px-4 py-3 text-left transition ${
                  result?.id === item.id ? "bg-indigo-50/70" : "hover:bg-slate-50"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-semibold text-indigo-600">
                    {item.ticket_key}
                  </span>
                  <span className="text-sm font-semibold text-slate-900">
                    {item.match_score}%
                  </span>
                </div>
                <p className="mt-1 line-clamp-1 text-xs font-medium text-slate-700">
                  {item.pr_title}
                </p>
                <div className="mt-1.5">
                  <Badge label={item.verdict} />
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
