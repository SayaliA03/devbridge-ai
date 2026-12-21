"use client";

import React, { useEffect, useState } from "react";
import { BarChart3, BookOpen, Plus, RefreshCw, Trash2 } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "@/lib/api";
import type { EvaluationResponse, GlossaryEntry } from "@/lib/types";
import { TopBar } from "@/components/TopBar";

export default function GlossaryAndEvalPage() {
  const [tab, setTab] = useState<"glossary" | "evaluation">("glossary");
  const [terms, setTerms] = useState<GlossaryEntry[]>([]);
  const [evalData, setEvalData] = useState<EvaluationResponse | null>(null);
  const [jpTerm, setJpTerm] = useState("");
  const [reading, setReading] = useState("");
  const [enTerm, setEnTerm] = useState("");
  const [category, setCategory] = useState("Engineering");
  const [contextNote, setContextNote] = useState("");
  const [retraining, setRetraining] = useState(false);
  const [error, setError] = useState("");

  const loadAll = async () => {
    try {
      const [g, e] = await Promise.all([api.listGlossary(), api.evaluation()]);
      setTerms(g);
      setEvalData(e);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load data");
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleAddTerm = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!jpTerm.trim() || !enTerm.trim()) return;
    setError("");
    try {
      await api.addGlossary({
        jp_term: jpTerm,
        reading,
        en_term: enTerm,
        category,
        context_note: contextNote,
      });
      setJpTerm("");
      setReading("");
      setEnTerm("");
      setContextNote("");
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add term");
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.deleteGlossary(id);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  };

  const handleRetrain = async () => {
    setRetraining(true);
    setError("");
    try {
      await api.retrain();
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Retraining failed");
    } finally {
      setRetraining(false);
    }
  };

  return (
    <div>
      <TopBar
        title="IT Glossary & Model Evaluation"
        description="Manage domain-specific JP ↔ EN engineering terminology and inspect live ML & retrieval benchmark metrics."
        rightSlot={
          <div className="flex rounded-lg border border-slate-200 bg-white p-1">
            <button
              type="button"
              onClick={() => setTab("glossary")}
              className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                tab === "glossary"
                  ? "bg-indigo-600 text-white"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <BookOpen className="h-3.5 w-3.5" />
              Glossary ({terms.length})
            </button>
            <button
              type="button"
              onClick={() => setTab("evaluation")}
              className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                tab === "evaluation"
                  ? "bg-indigo-600 text-white"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <BarChart3 className="h-3.5 w-3.5" />
              ML Evaluation
            </button>
          </div>
        }
      />

      {error && (
        <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {tab === "glossary" && (
        <div className="space-y-6">
          <form onSubmit={handleAddTerm} className="card p-5">
            <h2 className="text-sm font-semibold text-slate-900">
              Add Company-Specific JP ↔ EN Term
            </h2>
            <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
              <input
                type="text"
                placeholder="JP term (e.g., 障害)"
                value={jpTerm}
                onChange={(e) => setJpTerm(e.target.value)}
                className="input-field"
                required
              />
              <input
                type="text"
                placeholder="Reading (shougai)"
                value={reading}
                onChange={(e) => setReading(e.target.value)}
                className="input-field"
              />
              <input
                type="text"
                placeholder="English term (outage)"
                value={enTerm}
                onChange={(e) => setEnTerm(e.target.value)}
                className="input-field"
                required
              />
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="input-field"
              >
                {["Engineering", "Backend", "Security", "SRE", "DevOps", "FinTech", "QA", "Product"].map(
                  (cat) => (
                    <option key={cat} value={cat}>
                      {cat}
                    </option>
                  )
                )}
              </select>
              <button type="submit" className="btn-primary">
                <Plus className="h-4 w-4" />
                Add Term
              </button>
            </div>
            <input
              type="text"
              placeholder="Optional engineering context note..."
              value={contextNote}
              onChange={(e) => setContextNote(e.target.value)}
              className="input-field mt-3"
            />
          </form>

          <div className="card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-4 py-3 font-medium">Japanese</th>
                    <th className="px-4 py-3 font-medium">Reading</th>
                    <th className="px-4 py-3 font-medium">English Equivalent</th>
                    <th className="px-4 py-3 font-medium">Category</th>
                    <th className="px-4 py-3 font-medium">Context Note</th>
                    <th className="px-4 py-3 text-right font-medium">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {terms.map((t) => (
                    <tr key={t.id} className="hover:bg-slate-50/70">
                      <td className="px-4 py-2.5 font-semibold text-indigo-700">
                        {t.jp_term}
                      </td>
                      <td className="px-4 py-2.5 text-slate-500">{t.reading}</td>
                      <td className="px-4 py-2.5 font-medium text-slate-800">
                        {t.en_term}
                      </td>
                      <td className="px-4 py-2.5">
                        <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-600">
                          {t.category}
                        </span>
                      </td>
                      <td className="px-4 py-2.5 text-slate-600">
                        {t.context_note}
                      </td>
                      <td className="px-4 py-2.5 text-right">
                        <button
                          type="button"
                          onClick={() => handleDelete(t.id)}
                          className="rounded p-1 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                          aria-label={`Delete ${t.jp_term}`}
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {tab === "evaluation" && evalData && (
        <div className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-sm text-slate-600">
              Dataset:{" "}
              <strong>{evalData.ml_risk_model.dataset_size}</strong> historical
              tickets ({evalData.ml_risk_model.train_size} train /{" "}
              {evalData.ml_risk_model.test_size} test) · Winning model:{" "}
              <span className="font-mono font-semibold text-indigo-600">
                {evalData.ml_risk_model.best_model}
              </span>
            </p>
            <button
              type="button"
              onClick={handleRetrain}
              disabled={retraining}
              className="btn-secondary"
            >
              <RefreshCw className={`h-4 w-4 ${retraining ? "animate-spin" : ""}`} />
              {retraining ? "Retraining..." : "Retrain Models"}
            </button>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="card overflow-hidden">
              <div className="border-b border-slate-100 px-5 py-3.5">
                <h2 className="text-sm font-semibold text-slate-900">
                  Sprint Delay Predictor Comparison
                </h2>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 text-slate-500">
                    <tr>
                      <th className="px-4 py-2.5 font-medium">Model</th>
                      <th className="px-4 py-2.5 font-medium">ROC-AUC</th>
                      <th className="px-4 py-2.5 font-medium">F1</th>
                      <th className="px-4 py-2.5 font-medium">Precision</th>
                      <th className="px-4 py-2.5 font-medium">Recall</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {evalData.ml_risk_model.model_comparison.map((m) => (
                      <tr key={m.model_name}>
                        <td className="px-4 py-3 font-medium text-slate-800">
                          {m.model_name}
                        </td>
                        <td className="px-4 py-3 font-mono font-semibold text-indigo-600">
                          {m.roc_auc.toFixed(3)}
                        </td>
                        <td className="px-4 py-3 font-mono">{m.f1_score.toFixed(3)}</td>
                        <td className="px-4 py-3 font-mono">{m.precision.toFixed(3)}</td>
                        <td className="px-4 py-3 font-mono">{m.recall.toFixed(3)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="card p-5">
              <h2 className="text-sm font-semibold text-slate-900">
                Cross-Lingual Retrieval Benchmark (Baseline vs DevBridge Hybrid)
              </h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Evaluated on {evalData.cross_lingual_retrieval.queries_evaluated}{" "}
                labeled EN → JP/EN queries
              </p>
              <div className="mt-4 h-48 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={[
                      {
                        metric: "Recall@3",
                        Baseline: evalData.cross_lingual_retrieval.baseline_recall_at_3,
                        DevBridge: evalData.cross_lingual_retrieval.hybrid_recall_at_3,
                      },
                      {
                        metric: "MRR",
                        Baseline: evalData.cross_lingual_retrieval.baseline_mrr,
                        DevBridge: evalData.cross_lingual_retrieval.hybrid_mrr,
                      },
                    ]}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="metric" tick={{ fontSize: 12 }} />
                    <YAxis domain={[0, 1]} tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="Baseline" fill="#94a3b8" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="DevBridge" fill="#4f46e5" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="card p-5">
            <h2 className="text-sm font-semibold text-slate-900">
              Global Feature Importances ({evalData.ml_risk_model.best_model})
            </h2>
            <div className="mt-3 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={evalData.ml_risk_model.feature_importances}
                  layout="vertical"
                  margin={{ left: 30, right: 20 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis
                    type="category"
                    dataKey="label"
                    width={165}
                    tick={{ fontSize: 11 }}
                  />
                  <Tooltip />
                  <Bar dataKey="importance" fill="#4f46e5" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
