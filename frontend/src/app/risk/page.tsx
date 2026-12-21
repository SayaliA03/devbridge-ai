"use client";

import React, { useEffect, useState } from "react";
import { Sliders, ShieldAlert, CheckCircle2 } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "@/lib/api";
import type { RiskPredictResponse, RiskTicketItem } from "@/lib/types";
import { TopBar } from "@/components/TopBar";
import { Badge } from "@/components/Badge";

export default function RiskPage() {
  const [tickets, setTickets] = useState<RiskTicketItem[]>([]);
  const [selectedKey, setSelectedKey] = useState("");
  const [storyPoints, setStoryPoints] = useState(8);
  const [dependencies, setDependencies] = useState(4);
  const [reviewerLoad, setReviewerLoad] = useState(0.85);
  const [prChurn, setPrChurn] = useState(420);
  const [specRevisions, setSpecRevisions] = useState(4);
  const [handoffs, setHandoffs] = useState(4);
  const [ambiguity, setAmbiguity] = useState(64);
  const [unanswered, setUnanswered] = useState(true);
  const [crossLingual, setCrossLingual] = useState(true);
  const [prediction, setPrediction] = useState<RiskPredictResponse | null>(null);
  const [error, setError] = useState("");

  const selectTicket = (t: RiskTicketItem) => {
    setSelectedKey(t.ticket_key);
    setStoryPoints(t.story_points);
    setDependencies(t.dependency_count);
    setReviewerLoad(t.reviewer_load);
    setPrChurn(t.pr_churn_lines);
    setSpecRevisions(t.spec_revisions);
    setHandoffs(t.cross_team_handoffs);
    setAmbiguity(t.ambiguity_score);
    setUnanswered(t.has_unanswered_question);
    setCrossLingual(t.source_lang === "jp");
    setPrediction({
      delay_probability: t.delay_probability,
      risk_level: t.risk_level,
      model_name: t.model_name,
      contributions: t.contributions,
      recommendations: t.recommendations,
    });
  };

  useEffect(() => {
    api
      .listRiskTickets()
      .then((list) => {
        setTickets(list);
        if (list.length > 0) {
          selectTicket(list[0]);
        }
      })
      .catch((err) =>
        setError(err instanceof Error ? err.message : "Failed to load risk data")
      );
  }, []);

  const runSimulation = async () => {
    setError("");
    try {
      const res = await api.predictRisk({
        story_points: storyPoints,
        dependency_count: dependencies,
        reviewer_load: reviewerLoad,
        pr_churn_lines: prChurn,
        spec_revisions: specRevisions,
        cross_team_handoffs: handoffs,
        ambiguity_score: ambiguity,
        has_unanswered_question: unanswered,
        is_cross_lingual: crossLingual,
      });
      setPrediction(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Simulation failed");
    }
  };

  const chartData =
    prediction?.contributions.map((c) => ({
      name: c.label,
      impact: Number((c.impact * 100).toFixed(1)),
    })) || [];

  return (
    <div>
      <TopBar
        title="Sprint Delay Risk Simulator (ML)"
        description="Real scikit-learn prediction model with local feature-perturbation attribution — test what-if mitigations like splitting PRs or reassigning reviewers."
      />

      {error && (
        <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-5">
        <div className="card p-5 lg:col-span-2">
          <div className="flex items-center gap-2">
            <Sliders className="h-4 w-4 text-indigo-600" />
            <h2 className="text-sm font-semibold text-slate-900">
              What-If Parameters
            </h2>
          </div>

          <div className="mt-4 space-y-3.5 text-xs">
            <label className="block">
              <div className="mb-1 flex justify-between font-medium text-slate-700">
                <span>Story Points</span>
                <span className="font-mono">{storyPoints}</span>
              </div>
              <input
                type="range"
                min={1}
                max={13}
                value={storyPoints}
                onChange={(e) => setStoryPoints(Number(e.target.value))}
                className="w-full accent-indigo-600"
              />
            </label>

            <label className="block">
              <div className="mb-1 flex justify-between font-medium text-slate-700">
                <span>Service Dependencies</span>
                <span className="font-mono">{dependencies}</span>
              </div>
              <input
                type="range"
                min={0}
                max={10}
                value={dependencies}
                onChange={(e) => setDependencies(Number(e.target.value))}
                className="w-full accent-indigo-600"
              />
            </label>

            <label className="block">
              <div className="mb-1 flex justify-between font-medium text-slate-700">
                <span>Reviewer Load</span>
                <span className="font-mono">{Math.round(reviewerLoad * 100)}%</span>
              </div>
              <input
                type="range"
                min={0.1}
                max={1}
                step={0.05}
                value={reviewerLoad}
                onChange={(e) => setReviewerLoad(Number(e.target.value))}
                className="w-full accent-indigo-600"
              />
            </label>

            <label className="block">
              <div className="mb-1 flex justify-between font-medium text-slate-700">
                <span>PR Churn (Lines of Code)</span>
                <span className="font-mono">{prChurn}</span>
              </div>
              <input
                type="range"
                min={20}
                max={1000}
                step={20}
                value={prChurn}
                onChange={(e) => setPrChurn(Number(e.target.value))}
                className="w-full accent-indigo-600"
              />
            </label>

            <label className="block">
              <div className="mb-1 flex justify-between font-medium text-slate-700">
                <span>Spec Revisions</span>
                <span className="font-mono">{specRevisions}</span>
              </div>
              <input
                type="range"
                min={0}
                max={8}
                value={specRevisions}
                onChange={(e) => setSpecRevisions(Number(e.target.value))}
                className="w-full accent-indigo-600"
              />
            </label>

            <label className="block">
              <div className="mb-1 flex justify-between font-medium text-slate-700">
                <span>Spec Ambiguity Score</span>
                <span className="font-mono">{ambiguity}</span>
              </div>
              <input
                type="range"
                min={10}
                max={95}
                value={ambiguity}
                onChange={(e) => setAmbiguity(Number(e.target.value))}
                className="w-full accent-indigo-600"
              />
            </label>

            <label className="flex items-center gap-2 font-medium text-slate-700">
              <input
                type="checkbox"
                checked={unanswered}
                onChange={(e) => setUnanswered(e.target.checked)}
                className="rounded border-slate-300 text-indigo-600"
              />
              Open unanswered stakeholder question
            </label>
            <label className="flex items-center gap-2 font-medium text-slate-700">
              <input
                type="checkbox"
                checked={crossLingual}
                onChange={(e) => setCrossLingual(e.target.checked)}
                className="rounded border-slate-300 text-indigo-600"
              />
              Cross-lingual JP ↔ EN ticket
            </label>

            <button
              type="button"
              onClick={runSimulation}
              className="btn-primary mt-2 w-full"
            >
              Simulate Updated Risk
            </button>
          </div>
        </div>

        <div className="space-y-6 lg:col-span-3">
          {prediction && (
            <div className="card p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="text-xs font-medium text-slate-500">
                    Predicted Delay Probability · Model:{" "}
                    <span className="font-mono text-slate-700">
                      {prediction.model_name}
                    </span>
                  </p>
                  <div className="mt-1 flex items-center gap-3">
                    <span className="text-3xl font-bold text-slate-900">
                      {(prediction.delay_probability * 100).toFixed(1)}%
                    </span>
                    <Badge
                      label={`${prediction.risk_level} Risk`}
                      tone={prediction.risk_level}
                    />
                  </div>
                </div>
                <ShieldAlert className="h-8 w-8 text-indigo-600/80" />
              </div>

              <div className="mt-5">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Local Feature Impact (Percentage-Point Delta vs Median)
                </h3>
                <div className="mt-2 h-60 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={chartData}
                      layout="vertical"
                      margin={{ left: 20, right: 20 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis type="number" unit="%" tick={{ fontSize: 11 }} />
                      <YAxis
                        type="category"
                        dataKey="name"
                        width={150}
                        tick={{ fontSize: 11 }}
                      />
                      <Tooltip />
                      <ReferenceLine x={0} stroke="#64748b" />
                      <Bar dataKey="impact" name="Risk Impact (%)" radius={[0, 4, 4, 0]}>
                        {chartData.map((item) => (
                          <Cell
                            key={item.name}
                            fill={item.impact >= 0 ? "#e11d48" : "#10b981"}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="mt-4 rounded-lg border border-slate-200 bg-slate-50 p-3.5">
                <p className="text-xs font-semibold text-slate-700">
                  Recommended Mitigations
                </p>
                <ul className="mt-1.5 space-y-1 text-xs text-slate-600">
                  {prediction.recommendations.map((rec) => (
                    <li key={rec} className="flex items-start gap-2">
                      <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-600" />
                      <span>{rec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}

          <div className="card overflow-hidden">
            <div className="border-b border-slate-100 px-5 py-3.5">
              <h2 className="text-sm font-semibold text-slate-900">
                Active Sprint Risk Ranking (Click row to load)
              </h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-4 py-2.5 font-medium">Ticket</th>
                    <th className="px-4 py-2.5 font-medium">Lang</th>
                    <th className="px-4 py-2.5 font-medium">Pts</th>
                    <th className="px-4 py-2.5 font-medium">Load</th>
                    <th className="px-4 py-2.5 font-medium">Delay Prob</th>
                    <th className="px-4 py-2.5 font-medium">Risk</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {tickets.map((t) => (
                    <tr
                      key={t.ticket_key}
                      onClick={() => selectTicket(t)}
                      className={`cursor-pointer transition ${
                        selectedKey === t.ticket_key
                          ? "bg-indigo-50/70"
                          : "hover:bg-slate-50"
                      }`}
                    >
                      <td className="px-4 py-2.5">
                        <span className="font-mono font-semibold text-indigo-600">
                          {t.ticket_key}
                        </span>
                        <p className="max-w-[200px] truncate text-slate-600">
                          {t.title}
                        </p>
                      </td>
                      <td className="px-4 py-2.5">
                        <Badge
                          label={t.source_lang.toUpperCase()}
                          tone={t.source_lang}
                        />
                      </td>
                      <td className="px-4 py-2.5 font-mono">{t.story_points}</td>
                      <td className="px-4 py-2.5 font-mono">
                        {Math.round(t.reviewer_load * 100)}%
                      </td>
                      <td className="px-4 py-2.5 font-mono font-semibold">
                        {(t.delay_probability * 100).toFixed(0)}%
                      </td>
                      <td className="px-4 py-2.5">
                        <Badge label={t.risk_level} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
