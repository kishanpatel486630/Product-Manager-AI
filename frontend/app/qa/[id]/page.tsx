"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  FlaskConical,
  ArrowLeft,
  BarChart3,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Clock,
  ChevronRight,
  Download,
  RefreshCw,
  Sparkles,
  Target,
  Shield,
  Zap,
  Eye,
  FileText,
  Loader2,
  PartyPopper,
  ClipboardCheck,
} from "lucide-react";
import { cn } from "@/lib/utils";
import {
  getQAProject,
  getTestCases,
  getQAAnalytics,
  createQARun,
  getExportUrl,
} from "@/lib/api";
import type {
  QAProject,
  TestCaseListResponse,
  QAAnalytics,
  TestCategory,
} from "@/lib/types";

const categoryConfig: Record<
  string,
  { label: string; icon: any; color: string }
> = {
  ui: { label: "UI Testing", icon: Eye, color: "from-blue-500 to-cyan-500" },
  api: {
    label: "API Testing",
    icon: Zap,
    color: "from-purple-500 to-violet-500",
  },
  e2e: {
    label: "End-to-End",
    icon: Target,
    color: "from-emerald-500 to-green-500",
  },
  workflow: {
    label: "Workflow",
    icon: RefreshCw,
    color: "from-amber-500 to-orange-500",
  },
  performance: {
    label: "Performance",
    icon: BarChart3,
    color: "from-pink-500 to-rose-500",
  },
  security: {
    label: "Security",
    icon: Shield,
    color: "from-red-500 to-rose-600",
  },
  integration: {
    label: "Integration",
    icon: Sparkles,
    color: "from-teal-500 to-cyan-500",
  },
  regression: {
    label: "Regression",
    icon: FileText,
    color: "from-indigo-500 to-blue-500",
  },
};

export default function QAProjectPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.id as string;

  const [project, setProject] = useState<QAProject | null>(null);
  const [testData, setTestData] = useState<TestCaseListResponse | null>(null);
  const [analytics, setAnalytics] = useState<QAAnalytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [snapshotting, setSnapshotting] = useState(false);

  useEffect(() => {
    loadData();
  }, [projectId]);

  async function loadData() {
    try {
      const [proj, cases, stats] = await Promise.all([
        getQAProject(projectId),
        getTestCases(projectId),
        getQAAnalytics(projectId),
      ]);
      setProject(proj);
      setTestData(cases);
      setAnalytics(stats);
    } catch (err) {
      console.error("Failed to load project:", err);
    } finally {
      setLoading(false);
    }
  }

  async function handleSnapshot() {
    setSnapshotting(true);
    try {
      await createQARun(projectId);
      await loadData();
    } catch (err) {
      console.error(err);
    } finally {
      setSnapshotting(false);
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen p-8 flex items-center justify-center">
        <Loader2 className="h-8 w-8 text-emerald-400 animate-spin" />
      </div>
    );
  }

  if (!project || !analytics) {
    return (
      <div className="min-h-screen p-8 text-center">
        <p className="text-gray-500">Project not found</p>
      </div>
    );
  }

  const isComplete = project.status === "completed";
  const progressPct = analytics.overall_progress;

  return (
    <div className="min-h-screen p-8">
      {/* Back + title */}
      <div className="flex items-center justify-between mb-6 animate-fade-in">
        <div className="flex items-center gap-4">
          <button
            onClick={() => router.push("/qa")}
            className="p-2 rounded-lg text-gray-400 hover:text-gray-700 hover:bg-gray-100 transition-all"
          >
            <ArrowLeft className="h-5 w-5" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
              {project.name}
              {isComplete && <PartyPopper className="h-5 w-5 text-amber-500" />}
            </h1>
            <p className="text-sm text-gray-500">
              v{project.version} · {analytics.total_cases} test cases ·{" "}
              <span
                className={cn(
                  analytics.risk_level === "low"
                    ? "text-emerald-600"
                    : analytics.risk_level === "medium"
                      ? "text-amber-600"
                      : "text-red-600",
                )}
              >
                {analytics.risk_level.toUpperCase()} risk
              </span>
            </p>
          </div>
        </div>
        <div className="flex gap-3">
          <button
            onClick={handleSnapshot}
            disabled={snapshotting}
            className="flex items-center gap-2 rounded-xl bg-white border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 transition-all"
          >
            {snapshotting ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <RefreshCw className="h-4 w-4" />
            )}
            Save Snapshot
          </button>
          <Link
            href={`/qa/${projectId}/report`}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-emerald-500/25 hover:shadow-xl transition-all"
          >
            <Download className="h-4 w-4" />
            Export Report
          </Link>
        </div>
      </div>

      {/* Completion celebration */}
      {isComplete && (
        <div className="card p-6 mb-6 border-emerald-500/30 bg-emerald-500/5 animate-fade-in-up">
          <div className="flex items-center gap-4">
            <div className="h-12 w-12 rounded-xl bg-emerald-500/20 flex items-center justify-center">
              <PartyPopper className="h-6 w-6 text-emerald-400" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-emerald-700">
                All Tests Completed!
              </h3>
              <p className="text-sm text-emerald-600">
                Pass rate: {analytics.pass_rate.toFixed(1)}% · Export your final
                report below
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Stats Row */}
      <div className="grid grid-cols-2 md:grid-cols-6 gap-4 mb-6 animate-fade-in-up">
        {[
          {
            label: "Total",
            value: analytics.total_cases,
            color: "text-gray-900",
            bg: "bg-gray-100",
          },
          {
            label: "Passed",
            value: analytics.passed,
            color: "text-emerald-400",
            bg: "bg-emerald-500/20",
          },
          {
            label: "Failed",
            value: analytics.failed,
            color: "text-red-400",
            bg: "bg-red-500/20",
          },
          {
            label: "Blocked",
            value: analytics.blocked,
            color: "text-amber-400",
            bg: "bg-amber-500/20",
          },
          {
            label: "Skipped",
            value: analytics.skipped,
            color: "text-blue-400",
            bg: "bg-blue-500/20",
          },
          {
            label: "Pending",
            value: analytics.not_tested,
            color: "text-gray-500",
            bg: "bg-gray-100",
          },
        ].map((s) => (
          <div key={s.label} className="card p-4 text-center">
            <p className={cn("text-2xl font-bold", s.color)}>{s.value}</p>
            <p className="text-xs text-gray-500">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Progress bar */}
      <div
        className="card p-6 mb-6 animate-fade-in-up"
        style={{ animationDelay: "100ms" }}
      >
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-semibold text-gray-700">
            Overall Progress
          </h3>
          <span className="text-sm font-bold text-emerald-600">
            {progressPct.toFixed(1)}%
          </span>
        </div>
        <div className="h-3 bg-gray-100 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-emerald-500 to-teal-400 rounded-full transition-all duration-1000 ease-out"
            style={{ width: `${progressPct}%` }}
          />
        </div>
        <div className="flex justify-between mt-2 text-xs text-gray-400">
          <span>Pass Rate: {analytics.pass_rate.toFixed(1)}%</span>
          <span>{analytics.estimated_completion || "All tests completed"}</span>
        </div>
      </div>

      {/* Category Cards */}
      <h3 className="text-lg font-semibold text-gray-900 mb-4 animate-fade-in">
        Test Categories
      </h3>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        {analytics.by_category.map((cat, i) => {
          const cfg = categoryConfig[cat.category] || {
            label: cat.category,
            icon: ClipboardCheck,
            color: "from-slate-500 to-slate-600",
          };
          const CatIcon = cfg.icon;
          const catProgress =
            cat.total > 0
              ? ((cat.total - cat.not_tested) / cat.total) * 100
              : 0;

          return (
            <Link
              key={cat.category}
              href={`/qa/${projectId}/${cat.category}`}
              className="card p-5 hover:border-emerald-500/30 transition-all duration-300 group animate-fade-in-up"
              style={{ animationDelay: `${(i + 2) * 100}ms` }}
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-3">
                  <div
                    className={cn(
                      "h-10 w-10 rounded-lg bg-gradient-to-br flex items-center justify-center",
                      cfg.color,
                    )}
                  >
                    <CatIcon className="h-5 w-5 text-white" />
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-800 text-sm">
                      {cfg.label}
                    </h4>
                    <p className="text-xs text-gray-500">
                      {cat.total} test cases
                    </p>
                  </div>
                </div>
                <ChevronRight className="h-4 w-4 text-gray-400 group-hover:text-emerald-600 group-hover:translate-x-1 transition-all" />
              </div>

              {/* Mini progress */}
              <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden mb-2">
                <div
                  className={cn(
                    "h-full rounded-full bg-gradient-to-r",
                    cfg.color,
                    "transition-all duration-500",
                  )}
                  style={{ width: `${catProgress}%` }}
                />
              </div>

              <div className="flex gap-4 text-xs">
                <span className="text-emerald-400">✓ {cat.passed}</span>
                <span className="text-red-400">✗ {cat.failed}</span>
                <span className="text-amber-400">⊘ {cat.blocked}</span>
                <span className="text-gray-400 ml-auto">
                  {cat.pass_rate.toFixed(0)}%
                </span>
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
