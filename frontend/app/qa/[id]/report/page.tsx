"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  Download,
  FileText,
  File,
  FileSpreadsheet,
  Loader2,
  BarChart3,
  CheckCircle2,
  XCircle,
  AlertTriangle,
} from "lucide-react";
import { cn } from "@/lib/utils";
import {
  getQAProject,
  getQAAnalytics,
  getQARuns,
  getExportUrl,
} from "@/lib/api";
import type { QAProject, QAAnalytics, QARun } from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function ReportPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.id as string;

  const [project, setProject] = useState<QAProject | null>(null);
  const [analytics, setAnalytics] = useState<QAAnalytics | null>(null);
  const [runs, setRuns] = useState<QARun[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [p, a, r] = await Promise.all([
          getQAProject(projectId),
          getQAAnalytics(projectId),
          getQARuns(projectId),
        ]);
        setProject(p);
        setAnalytics(a);
        setRuns(r);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [projectId]);

  if (loading) {
    return (
      <div className="min-h-screen p-8 flex items-center justify-center">
        <Loader2 className="h-8 w-8 text-emerald-400 animate-spin" />
      </div>
    );
  }

  if (!project || !analytics) return null;

  const exportFormats = [
    {
      format: "markdown" as const,
      label: "Markdown",
      desc: "Perfect for GitHub, wikis, and docs",
      icon: FileText,
      color: "from-blue-500 to-cyan-500",
    },
    {
      format: "pdf" as const,
      label: "PDF",
      desc: "Professional report for stakeholders",
      icon: File,
      color: "from-red-500 to-rose-500",
    },
    {
      format: "docx" as const,
      label: "Word (DOCX)",
      desc: "Editable document for team review",
      icon: FileSpreadsheet,
      color: "from-blue-600 to-indigo-500",
    },
  ];

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="flex items-center gap-4 mb-8 animate-fade-in">
          <button
            onClick={() => router.push(`/qa/${projectId}`)}
            className="p-2 rounded-lg text-gray-400 hover:text-gray-700 hover:bg-gray-100 transition-all"
          >
            <ArrowLeft className="h-5 w-5" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Export QA Report
            </h1>
            <p className="text-sm text-gray-500">
              {project.name} · v{project.version}
            </p>
          </div>
        </div>

        {/* Summary card */}
        <div className="card p-6 mb-6 animate-fade-in-up">
          <h3 className="text-sm font-semibold text-gray-700 mb-4">
            Report Summary
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="flex items-center justify-center gap-1 mb-1">
                <BarChart3 className="h-4 w-4 text-primary-400" />
              </div>
              <p className="text-2xl font-bold text-gray-900">
                {analytics.total_cases}
              </p>
              <p className="text-xs text-gray-500">Total</p>
            </div>
            <div className="text-center">
              <div className="flex items-center justify-center gap-1 mb-1">
                <CheckCircle2 className="h-4 w-4 text-emerald-500" />
              </div>
              <p className="text-2xl font-bold text-emerald-600">
                {analytics.passed}
              </p>
              <p className="text-xs text-gray-500">Passed</p>
            </div>
            <div className="text-center">
              <div className="flex items-center justify-center gap-1 mb-1">
                <XCircle className="h-4 w-4 text-red-400" />
              </div>
              <p className="text-2xl font-bold text-red-500">
                {analytics.failed}
              </p>
              <p className="text-xs text-gray-500">Failed</p>
            </div>
            <div className="text-center">
              <div className="flex items-center justify-center gap-1 mb-1">
                <AlertTriangle className="h-4 w-4 text-amber-500" />
              </div>
              <p className="text-2xl font-bold text-amber-600">
                {analytics.pass_rate.toFixed(1)}%
              </p>
              <p className="text-xs text-gray-500">Pass Rate</p>
            </div>
          </div>
        </div>

        {/* Export buttons */}
        <h3 className="text-sm font-semibold text-gray-700 mb-4 animate-fade-in">
          Choose Export Format
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          {exportFormats.map((fmt, i) => {
            const Icon = fmt.icon;
            return (
              <a
                key={fmt.format}
                href={getExportUrl(projectId, fmt.format)}
                download
                className="card p-6 text-center hover:border-emerald-500/30 transition-all duration-300 group animate-fade-in-up"
                style={{ animationDelay: `${i * 100}ms` }}
              >
                <div
                  className={cn(
                    "h-14 w-14 mx-auto rounded-xl bg-gradient-to-br flex items-center justify-center mb-4 shadow-lg",
                    fmt.color,
                  )}
                >
                  <Icon className="h-7 w-7 text-white" />
                </div>
                <h4 className="font-semibold text-gray-900 mb-1">
                  {fmt.label}
                </h4>
                <p className="text-xs text-gray-500 mb-4">{fmt.desc}</p>
                <span className="inline-flex items-center gap-1.5 text-xs text-emerald-600 font-medium group-hover:underline">
                  <Download className="h-3 w-3" />
                  Download
                </span>
              </a>
            );
          })}
        </div>

        {/* Past runs */}
        {runs.length > 0 && (
          <div
            className="animate-fade-in-up"
            style={{ animationDelay: "300ms" }}
          >
            <h3 className="text-sm font-semibold text-gray-700 mb-4">
              Test Run History
            </h3>
            <div className="space-y-3">
              {runs.map((run) => (
                <div key={run.id} className="card p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        Run v{run.version} —{" "}
                        {new Date(run.run_date).toLocaleDateString()}
                      </p>
                      <p className="text-xs text-gray-500 mt-0.5">
                        {run.total_cases} cases · {run.passed} passed ·{" "}
                        {run.failed} failed · {run.pass_rate.toFixed(1)}% pass
                        rate
                      </p>
                    </div>
                    <span
                      className={cn(
                        "text-xs px-2.5 py-1 rounded-full",
                        run.risk_level === "low"
                          ? "bg-emerald-100 text-emerald-700"
                          : run.risk_level === "medium"
                            ? "bg-amber-100 text-amber-700"
                            : "bg-red-100 text-red-600",
                      )}
                    >
                      {run.risk_level} risk
                    </span>
                  </div>
                  {run.summary && (
                    <div className="mt-3 pt-3 border-t border-gray-100">
                      <p className="text-xs text-gray-500 whitespace-pre-wrap line-clamp-4">
                        {run.summary}
                      </p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
