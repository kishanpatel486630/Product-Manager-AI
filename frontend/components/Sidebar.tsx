"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  PlusCircle,
  History,
  Sparkles,
  Settings,
  ChevronLeft,
  ChevronRight,
  Zap,
  FlaskConical,
  Brain,
} from "lucide-react";
import { useState } from "react";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/meetings/new", label: "New Meeting", icon: PlusCircle },
  { href: "/meetings/history", label: "Meeting History", icon: History },
];

export default function Sidebar() {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);

  return (
    <aside
      className={cn(
        "fixed left-0 top-0 z-40 h-screen transition-all duration-300 flex flex-col border-r border-white/10",
        "bg-gradient-to-b from-slate-900 via-slate-900 to-primary-950",
        collapsed ? "w-[68px]" : "w-64",
      )}
    >
      {/* Logo */}
      <div className="flex h-16 items-center justify-between px-4 border-b border-white/5">
        {!collapsed && (
          <div className="flex items-center gap-2.5 animate-fade-in">
            <div className="relative">
              <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-primary-500 to-purple-500 flex items-center justify-center shadow-lg shadow-primary-500/30">
                <Sparkles className="h-4.5 w-4.5 text-white" />
              </div>
              <div className="absolute -top-0.5 -right-0.5 h-2.5 w-2.5 rounded-full bg-green-400 border-2 border-slate-900 animate-pulse" />
            </div>
            <div>
              <span className="text-base font-bold text-white tracking-tight">
                AI Scribe
              </span>
              <span className="block text-[10px] text-primary-400 font-medium -mt-0.5">
                Requirements Engine
              </span>
            </div>
          </div>
        )}
        {collapsed && (
          <div className="mx-auto">
            <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-primary-500 to-purple-500 flex items-center justify-center shadow-lg shadow-primary-500/30">
              <Sparkles className="h-4.5 w-4.5 text-white" />
            </div>
          </div>
        )}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className={cn(
            "p-1 rounded-md text-slate-500 hover:text-white hover:bg-white/5 transition-all duration-200",
            collapsed && "mx-auto mt-2",
          )}
        >
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 px-2.5 py-4 overflow-y-auto">
        {navItems.map((item) => {
          const isActive =
            pathname === item.href ||
            (item.href !== "/" && pathname.startsWith(item.href));
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 relative",
                isActive
                  ? "bg-white/10 text-white shadow-lg shadow-primary-500/5"
                  : "text-slate-400 hover:bg-white/5 hover:text-white",
              )}
            >
              {isActive && (
                <div className="absolute left-0 top-1/2 -translate-y-1/2 w-[3px] h-5 rounded-r-full bg-gradient-to-b from-primary-400 to-purple-400" />
              )}
              <item.icon
                className={cn(
                  "h-5 w-5 flex-shrink-0 transition-all duration-200",
                  isActive
                    ? "text-primary-400"
                    : "group-hover:text-primary-400",
                )}
              />
              {!collapsed && (
                <span className="transition-all duration-200">
                  {item.label}
                </span>
              )}
              {isActive && !collapsed && (
                <Zap className="h-3 w-3 text-primary-400 ml-auto" />
              )}
            </Link>
          );
        })}

        {/* ── QA Reports — top-level nav item ── */}
        <div className="mt-2 pt-2 border-t border-white/5">
          <Link
            href="/qa"
            className={cn(
              "group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 relative",
              pathname === "/qa" ||
                pathname.startsWith("/qa/") ||
                pathname.startsWith("/qa-ai")
                ? "bg-white/10 text-white shadow-lg shadow-emerald-500/5"
                : "text-slate-400 hover:bg-white/5 hover:text-white",
            )}
          >
            {(pathname === "/qa" ||
              pathname.startsWith("/qa/") ||
              pathname.startsWith("/qa-ai")) && (
              <div className="absolute left-0 top-1/2 -translate-y-1/2 w-[3px] h-5 rounded-r-full bg-gradient-to-b from-emerald-400 to-teal-400" />
            )}
            <FlaskConical
              className={cn(
                "h-5 w-5 flex-shrink-0 transition-all duration-200",
                pathname === "/qa" ||
                  pathname.startsWith("/qa/") ||
                  pathname.startsWith("/qa-ai")
                  ? "text-emerald-400"
                  : "group-hover:text-emerald-400",
              )}
            />
            {!collapsed && <span>QA Testing</span>}
            {(pathname === "/qa" ||
              pathname.startsWith("/qa/") ||
              pathname.startsWith("/qa-ai")) &&
              !collapsed && (
                <Zap className="h-3 w-3 text-emerald-400 ml-auto" />
              )}
          </Link>
        </div>
      </nav>

      {/* Quick actions */}
      {!collapsed && (
        <div className="px-3 pb-2 space-y-2 animate-fade-in">
          <Link
            href="/qa-ai"
            className="flex items-center justify-center gap-2 w-full rounded-xl bg-gradient-to-r from-violet-600 to-purple-600 px-3 py-2 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 hover:shadow-xl hover:shadow-violet-500/30 transition-all duration-300 hover:-translate-y-0.5"
          >
            <Brain className="h-4 w-4" />
            New QA AI
          </Link>
          <Link
            href="/qa/new"
            className="flex items-center justify-center gap-2 w-full rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 px-3 py-2 text-sm font-semibold text-white shadow-lg shadow-emerald-500/25 hover:shadow-xl hover:shadow-emerald-500/30 transition-all duration-300 hover:-translate-y-0.5"
          >
            <FlaskConical className="h-4 w-4" />
            New QA Analysis
          </Link>
        </div>
      )}

      {/* Footer */}
      <div className="border-t border-white/5 px-2.5 py-3">
        <Link
          href="/settings"
          className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-slate-500 hover:bg-white/5 hover:text-slate-300 transition-all duration-200"
        >
          <Settings className="h-5 w-5 flex-shrink-0" />
          {!collapsed && <span>Settings</span>}
        </Link>
      </div>
    </aside>
  );
}
