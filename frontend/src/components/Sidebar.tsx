"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  MessageSquareCode,
  GitPullRequest,
  ShieldAlert,
  Search,
  BookOpen,
  Menu,
  X,
  Zap,
} from "lucide-react";
import { api } from "@/lib/api";

const NAV_ITEMS = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/tickets", label: "Ticket Workbench", icon: MessageSquareCode },
  { href: "/pr-checker", label: "Spec-to-PR Checker", icon: GitPullRequest },
  { href: "/risk", label: "Sprint Risk ML", icon: ShieldAlert },
  { href: "/search", label: "Semantic Search", icon: Search },
  { href: "/glossary", label: "Glossary & Eval", icon: BookOpen },
];

export function Sidebar() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [status, setStatus] = useState<"checking" | "online" | "offline">("checking");
  const [llmMode, setLlmMode] = useState("hybrid-local");

  useEffect(() => {
    let mounted = true;
    api
      .health()
      .then((res) => {
        if (!mounted) return;
        setStatus("online");
        setLlmMode(res.llm_mode);
      })
      .catch(() => {
        if (!mounted) return;
        setStatus("offline");
      });
    return () => {
      mounted = false;
    };
  }, []);

  const navContent = (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-3 border-b border-slate-200 px-5 py-4">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-600 text-white shadow-sm">
          <Zap className="h-5 w-5" />
        </div>
        <div>
          <p className="text-sm font-semibold tracking-tight text-slate-900">
            DevBridge AI
          </p>
          <p className="text-[11px] font-medium text-slate-500">
            JP ↔ EN Engineering Hub
          </p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active =
            item.href === "/"
              ? pathname === "/"
              : pathname.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setOpen(false)}
              className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
                active
                  ? "bg-indigo-50 text-indigo-700"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`}
            >
              <Icon
                className={`h-4 w-4 ${active ? "text-indigo-600" : "text-slate-400"}`}
              />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-slate-200 p-4">
        <div className="rounded-lg bg-slate-50 p-3">
          <div className="flex items-center gap-2">
            <span
              className={`h-2 w-2 rounded-full ${
                status === "online"
                  ? "bg-emerald-500"
                  : status === "offline"
                  ? "bg-rose-500"
                  : "bg-amber-400"
              }`}
            />
            <span className="text-xs font-medium text-slate-700">
              API{" "}
              {status === "online"
                ? "Connected"
                : status === "offline"
                ? "Offline"
                : "Checking..."}
            </span>
          </div>
          <p className="mt-1 text-[11px] text-slate-500">
            Mode: <span className="font-mono text-slate-700">{llmMode}</span>
          </p>
        </div>
      </div>
    </div>
  );

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="fixed left-4 top-4 z-40 rounded-lg border border-slate-200 bg-white p-2 text-slate-700 shadow-sm lg:hidden"
        aria-label="Open menu"
      >
        <Menu className="h-5 w-5" />
      </button>

      {open && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/40"
            onClick={() => setOpen(false)}
          />
          <aside className="relative z-10 w-64 bg-white shadow-xl">
            <button
              type="button"
              onClick={() => setOpen(false)}
              className="absolute right-3 top-3 rounded-md p-1.5 text-slate-500 hover:bg-slate-100"
              aria-label="Close menu"
            >
              <X className="h-4 w-4" />
            </button>
            {navContent}
          </aside>
        </div>
      )}

      <aside className="hidden w-64 shrink-0 border-r border-slate-200 bg-white lg:block">
        <div className="sticky top-0 h-screen">{navContent}</div>
      </aside>
    </>
  );
}
