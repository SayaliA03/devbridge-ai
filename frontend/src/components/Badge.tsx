"use client";

import React from "react";

const TONE_MAP: Record<string, string> = {
  Critical: "bg-rose-50 text-rose-700 ring-rose-600/20",
  High: "bg-amber-50 text-amber-700 ring-amber-600/20",
  Medium: "bg-sky-50 text-sky-700 ring-sky-600/20",
  Low: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  Covered: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  Partial: "bg-amber-50 text-amber-700 ring-amber-600/20",
  Missing: "bg-rose-50 text-rose-700 ring-rose-600/20",
  Aligned: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  "Needs Review": "bg-amber-50 text-amber-700 ring-amber-600/20",
  "Blocking Gaps": "bg-rose-50 text-rose-700 ring-rose-600/20",
  jp: "bg-indigo-50 text-indigo-700 ring-indigo-600/20",
  en: "bg-slate-100 text-slate-700 ring-slate-500/20",
};

interface BadgeProps {
  label: string;
  tone?: string;
}

export function Badge({ label, tone }: BadgeProps) {
  const key = tone ?? label;
  const classes =
    TONE_MAP[key] || "bg-slate-100 text-slate-700 ring-slate-500/20";
  return (
    <span
      className={`inline-flex items-center rounded-md px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${classes}`}
    >
      {label}
    </span>
  );
}
