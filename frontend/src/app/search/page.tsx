"use client";

import React, { useState } from "react";
import { Search, Sparkles } from "lucide-react";
import { api } from "@/lib/api";
import type { SearchResponse } from "@/lib/types";
import { TopBar } from "@/components/TopBar";
import { Badge } from "@/components/Badge";

const QUICK_QUERIES = [
  "checkout double charge race condition",
  "CSV export permission security",
  "invoice latency Redis cache",
  "audit log encryption compliance",
  "webhook outage preventive alert",
];

export default function SearchPage() {
  const [query, setQuery] = useState("checkout double charge race condition");
  const [sourceFilter, setSourceFilter] = useState("all");
  const [data, setData] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const runSearch = async (overrideQuery?: string) => {
    const q = (overrideQuery ?? query).trim();
    if (!q) return;
    setLoading(true);
    setError("");
    try {
      const res = await api.search({
        query: q,
        top_k: 8,
        source_filter: sourceFilter,
      });
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Search failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <TopBar
        title="Cross-Lingual Semantic Search"
        description="Search Japanese tickets, English pull requests, and technical glossary terms together using glossary-bridged hybrid retrieval."
      />

      <div className="card p-5">
        <div className="flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") runSearch();
              }}
              placeholder="Search in English (or Japanese) across all artifacts..."
              className="input-field pl-9"
            />
          </div>
          <select
            value={sourceFilter}
            onChange={(e) => setSourceFilter(e.target.value)}
            className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
          >
            <option value="all">All Languages</option>
            <option value="jp">Japanese Sources Only</option>
            <option value="en">English Sources Only</option>
          </select>
          <button
            type="button"
            onClick={() => runSearch()}
            disabled={loading}
            className="btn-primary"
          >
            <Sparkles className="h-4 w-4" />
            {loading ? "Searching..." : "Search"}
          </button>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-500">Try:</span>
          {QUICK_QUERIES.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => {
                setQuery(q);
                runSearch(q);
              }}
              className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs text-slate-600 transition hover:border-indigo-300 hover:bg-indigo-50 hover:text-indigo-700"
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="mt-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {data && (
        <div className="mt-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-600">
            <span>
              Found <strong>{data.results.length}</strong> match(es) across{" "}
              <strong>{data.total_indexed}</strong> indexed engineering artifacts.
            </span>
            {data.expanded_terms.length > 0 && (
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="text-slate-500">Cross-lingual expansion:</span>
                {data.expanded_terms.slice(0, 6).map((term) => (
                  <span
                    key={term}
                    className="rounded bg-indigo-50 px-2 py-0.5 font-medium text-indigo-700"
                  >
                    {term}
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="space-y-3">
            {data.results.map((item, idx) => (
              <div key={`${item.doc_type}-${item.ref_id}-${idx}`} className="card p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide text-slate-600">
                      {item.doc_type}
                    </span>
                    <span className="font-mono text-xs font-semibold text-indigo-600">
                      {item.ref_id}
                    </span>
                    <Badge
                      label={item.source_lang.toUpperCase()}
                      tone={item.source_lang}
                    />
                  </div>
                  <span className="rounded-md bg-emerald-50 px-2 py-0.5 font-mono text-xs font-semibold text-emerald-700">
                    {(item.score * 100).toFixed(1)}% relevance
                  </span>
                </div>
                <h3 className="mt-2 text-sm font-semibold text-slate-900">
                  {item.title}
                </h3>
                <p className="mt-1 text-xs text-slate-600">{item.snippet}</p>
              </div>
            ))}
            {data.results.length === 0 && (
              <div className="card p-8 text-center text-sm text-slate-500">
                No matching artifacts found. Try broadening your query or switching
                language filters.
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
