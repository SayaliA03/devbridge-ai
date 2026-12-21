"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BookOpen,
  GitPullRequest,
  RefreshCw,
  ShieldAlert,
  TrendingUp,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "@/lib/api";
import type { OverviewResponse } from "@/lib/types";
import { TopBar } from "@/components/TopBar";
import { MetricCard } from "@/components/MetricCard";
import { Badge } from "@/components/Badge";

const RISK_COLORS: Record<string, string> = {
  Critical: "#e11d48",
  High: "#f59e0b",
  Medium: "#0284c7",
  Low: "#10b981",
};

export default function OverviewPage() {
  const [data, setData] = useState<OverviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.overview();
      setData(res);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to connect to DevBridge AI backend."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div>
      <TopBar
        title="Engineering Alignment Overview"
        description="Real-time delivery health, cross-lingual requirement risk, and Spec-to-PR consistency across Tokyo and global engineering teams."
        rightSlot={
          <>
            <button onClick={load} className="btn-secondary" type="button">
              <RefreshCw className="h-4 w-4" />
              Refresh
            </button>
            <Link href="/tickets" className="btn-primary">
              Analyze JP Ticket
              <ArrowRight className="h-4 w-4" />
            </Link>
          </>
        }
      />

      {error && (
        <div className="mb-6 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          <p className="font-medium">Backend connection failed</p>
          <p className="mt-1">
            {error}. Start the FastAPI server on{" "}
            <code className="rounded bg-rose-100 px-1.5 py-0.5 text-xs">
              {api.baseUrl}
            </code>{" "}
            and click Refresh.
          </p>
        </div>
      )}

      {loading && !data ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="card h-28 animate-pulse bg-slate-100" />
          ))}
        </div>
      ) : null}

      {data && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <MetricCard
              title="Sprint Health Score"
              value={`${data.sprint_health_score}/100`}
              subtitle={`ML model ROC-AUC: ${data.top_model_auc.toFixed(3)}`}
              icon={Activity}
              accent="indigo"
            />
            <MetricCard
              title="Avg Spec-to-PR Match"
              value={`${data.avg_alignment_score}%`}
              subtitle={`Across ${data.pr_checks_count} verified pull request(s)`}
              icon={GitPullRequest}
              accent="emerald"
            />
            <MetricCard
              title="High / Critical Risk"
              value={`${data.high_risk_tickets} / ${data.total_tickets}`}
              subtitle={`${data.jp_tickets_count} JP source · ${data.en_tickets_count} EN source`}
              icon={ShieldAlert}
              accent="rose"
            />
            <MetricCard
              title="IT Glossary Terms"
              value={data.glossary_terms_count}
              subtitle={`Avg ambiguity index: ${data.avg_ambiguity_score}/100`}
              icon={BookOpen}
              accent="amber"
            />
          </div>

          <div className="mt-6 grid gap-6 lg:grid-cols-3">
            <div className="card p-5 lg:col-span-2">
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h2 className="text-sm font-semibold text-slate-900">
                    Spec-to-PR Alignment & Rework Trend
                  </h2>
                  <p className="text-xs text-slate-500">
                    Historical sprint progression after adopting cross-lingual checks
                  </p>
                </div>
                <TrendingUp className="h-4 w-4 text-emerald-600" />
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={data.alignment_trend}>
                    <defs>
                      <linearGradient id="alignFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#4f46e5" stopOpacity={0.22} />
                        <stop offset="95%" stopColor="#4f46e5" stopOpacity={0.0} />
                      </linearGradient>
                      <linearGradient id="reworkFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#e11d48" stopOpacity={0.18} />
                        <stop offset="95%" stopColor="#e11d48" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="sprint" tick={{ fontSize: 12 }} stroke="#64748b" />
                    <YAxis tick={{ fontSize: 12 }} stroke="#64748b" unit="%" />
                    <Tooltip />
                    <Area
                      type="monotone"
                      dataKey="alignment"
                      name="Alignment %"
                      stroke="#4f46e5"
                      strokeWidth={2}
                      fill="url(#alignFill)"
                    />
                    <Area
                      type="monotone"
                      dataKey="reworkRate"
                      name="Rework Rate %"
                      stroke="#e11d48"
                      strokeWidth={2}
                      fill="url(#reworkFill)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card p-5">
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h2 className="text-sm font-semibold text-slate-900">
                    ML Delay Risk Distribution
                  </h2>
                  <p className="text-xs text-slate-500">
                    Active sprint tickets by predicted risk tier
                  </p>
                </div>
                <AlertTriangle className="h-4 w-4 text-amber-500" />
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.risk_distribution}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="name" tick={{ fontSize: 12 }} stroke="#64748b" />
                    <YAxis allowDecimals={false} tick={{ fontSize: 12 }} stroke="#64748b" />
                    <Tooltip />
                    <Bar dataKey="value" name="Tickets" radius={[6, 6, 0, 0]}>
                      {data.risk_distribution.map((entry) => (
                        <Cell
                          key={entry.name}
                          fill={RISK_COLORS[entry.name] || "#6366f1"}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="mt-6 grid gap-6 lg:grid-cols-2">
            <div className="card overflow-hidden">
              <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
                <h2 className="text-sm font-semibold text-slate-900">
                  Recent Bilingual Tickets
                </h2>
                <Link
                  href="/tickets"
                  className="text-xs font-medium text-indigo-600 hover:text-indigo-700"
                >
                  Open workbench →
                </Link>
              </div>
              <div className="divide-y divide-slate-100">
                {data.recent_tickets.map((t) => (
                  <div
                    key={t.ticket_key}
                    className="flex items-center justify-between gap-3 px-5 py-3.5 hover:bg-slate-50/70"
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-semibold text-slate-600">
                          {t.ticket_key}
                        </span>
                        <Badge label={t.source_lang.toUpperCase()} tone={t.source_lang} />
                        <Badge label={t.implied_urgency} />
                      </div>
                      <p className="mt-1 truncate text-sm font-medium text-slate-800">
                        {t.title}
                      </p>
                    </div>
                    <div className="shrink-0 text-right">
                      <Badge label={`${t.risk_level} Risk`} tone={t.risk_level} />
                      <p className="mt-1 text-[11px] text-slate-500">
                        {(t.delay_probability * 100).toFixed(0)}% delay prob
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="card overflow-hidden">
              <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
                <h2 className="text-sm font-semibold text-slate-900">
                  Recent Spec-to-PR Checks
                </h2>
                <Link
                  href="/pr-checker"
                  className="text-xs font-medium text-indigo-600 hover:text-indigo-700"
                >
                  Verify PR →
                </Link>
              </div>
              <div className="divide-y divide-slate-100">
                {data.recent_pr_checks.map((p) => (
                  <div
                    key={p.id}
                    className="flex items-center justify-between gap-3 px-5 py-3.5 hover:bg-slate-50/70"
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-semibold text-indigo-600">
                          {p.ticket_key}
                        </span>
                        <span className="truncate text-xs text-slate-400">
                          {p.repo_name}
                        </span>
                      </div>
                      <p className="mt-1 truncate text-sm font-medium text-slate-800">
                        {p.pr_title}
                      </p>
                    </div>
                    <div className="shrink-0 text-right">
                      <p className="text-sm font-semibold text-slate-900">
                        {p.match_score}%
                      </p>
                      <Badge label={p.verdict} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
