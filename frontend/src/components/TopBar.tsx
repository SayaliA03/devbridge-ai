"use client";

import React from "react";
import { Globe } from "lucide-react";

interface TopBarProps {
  title: string;
  description: string;
  rightSlot?: React.ReactNode;
}

export function TopBar({ title, description, rightSlot }: TopBarProps) {
  return (
    <header className="mb-6 flex flex-col gap-3 border-b border-slate-200 pb-5 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <div className="flex items-center gap-2 text-xs font-medium text-indigo-600">
          <Globe className="h-3.5 w-3.5" />
          <span>Japan ↔ Global Engineering Workspace</span>
        </div>
        <h1 className="mt-1 text-2xl font-semibold tracking-tight text-slate-900">
          {title}
        </h1>
        <p className="mt-0.5 text-sm text-slate-500">{description}</p>
      </div>
      {rightSlot && <div className="flex items-center gap-2.5">{rightSlot}</div>}
    </header>
  );
}
