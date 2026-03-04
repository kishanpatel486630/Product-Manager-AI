"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  FlaskConical,
  Plus,
  Trash2,
  Pencil,
  ArrowRight,
  ClipboardCheck,
  BarChart3,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Brain,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { getQAProjects, deleteQAProject, updateQAProject } from "@/lib/api";
import type { QAProject, QAProjectUpdate } from "@/lib/types";
import EditModal from "@/components/EditModal";
import ConfirmModal from "@/components/ConfirmModal";
import {
  getQAAiProjects,
  deleteQAAiProject,
  type QAAiStoredProject,
} from "@/lib/qaAiStorage";

const statusConfig: Record<
  string,
  { label: string; color: string; icon: any }
> = {
  draft: {
    label: "Draft",
    color: "bg-gray-100 text-gray-500",
    icon: Clock,
  },
  in_progress: {
    label: "In Progress",
    color: "bg-amber-100 text-amber-700",
    icon: AlertTriangle,
  },
  completed: {
    label: "Completed",
    color: "bg-emerald-100 text-emerald-700",
    icon: CheckCircle2,
  },
  archived: {
    label: "Archived",
    color: "bg-gray-100 text-gray-400",
    icon: Clock,
  },
};

export default function QAHomePage() {
  const router = useRouter();
  const [projects, setProjects] = useState<QAProject[]>([]);
  const [aiProjects, setAiProjects] = useState<QAAiStoredProject[]>([]);
  const [loading, setLoading] = useState(true);
  const [editTarget, setEditTarget] = useState<QAProject | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<QAProject | null>(null);
  const [deleteAiTarget, setDeleteAiTarget] =
    useState<QAAiStoredProject | null>(null);

  useEffect(() => {
    loadProjects();
    setAiProjects(getQAAiProjects());
  }, []);

  async function loadProjects() {
    try {
      const res = await getQAProjects(0, 50);
      setProjects(res.projects);
    } catch (err) {
      console.error("Failed to load QA projects:", err);
    } finally {
      setLoading(false);
    }
  }

  async function handleSaveEdit(values: Record<string, string>) {
    if (!editTarget) return;
    const data: QAProjectUpdate = {
      name: values.name || undefined,
      version: values.version || undefined,
      description: values.description || undefined,
      status: (values.status as any) || undefined,
    };
    const updated = await updateQAProject(editTarget.id, data);
    setProjects((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
  }

  async function handleConfirmDelete() {
    if (!deleteTarget) return;
    await deleteQAProject(deleteTarget.id);
    setProjects((prev) => prev.filter((p) => p.id !== deleteTarget.id));
  }

  async function handleConfirmDeleteAi() {
    if (!deleteAiTarget) return;
    deleteQAAiProject(deleteAiTarget.id);
    setAiProjects((prev) => prev.filter((p) => p.id !== deleteAiTarget.id));
    setDeleteAiTarget(null);
  }

  const totalProjects = projects.length + aiProjects.length;
  const totalTestCases =
    projects.reduce((s, p) => s + p.total_cases, 0) +
    aiProjects.reduce((s, p) => s + p.stats.test_cases, 0);

  return (
    <div className="min-h-screen p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-8 animate-fade-in">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-500 flex items-center justify-center shadow-lg shadow-emerald-500/30">
              <FlaskConical className="h-5 w-5 text-white" />
            </div>
            QA Analysis Reports
          </h1>
          <p className="text-gray-500 mt-2">
            AI-powered test case generation and quality tracking
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link
            href="/qa-ai"
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-purple-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 hover:shadow-xl hover:shadow-violet-500/30 transition-all duration-300 hover:-translate-y-0.5"
          >
            <Brain className="h-4 w-4" />
            New QA AI
          </Link>
          <Link
            href="/qa/new"
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-emerald-500/25 hover:shadow-xl hover:shadow-emerald-500/30 transition-all duration-300 hover:-translate-y-0.5"
          >
            <Plus className="h-4 w-4" />
            New QA Analysis
          </Link>
        </div>
      </div>

      {/* Stats Row */}
      {totalProjects > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8 animate-fade-in-up">
          <div className="card p-4">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-lg bg-primary-500/20 flex items-center justify-center">
                <ClipboardCheck className="h-5 w-5 text-primary-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">
                  {totalProjects}
                </p>
                <p className="text-xs text-gray-500">Total Projects</p>
              </div>
            </div>
          </div>
          <div className="card p-4">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-lg bg-emerald-500/20 flex items-center justify-center">
                <CheckCircle2 className="h-5 w-5 text-emerald-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">
                  {projects.filter((p) => p.status === "completed").length}
                </p>
                <p className="text-xs text-gray-500">Completed</p>
              </div>
            </div>
          </div>
          <div className="card p-4">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-lg bg-amber-500/20 flex items-center justify-center">
                <BarChart3 className="h-5 w-5 text-amber-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">
                  {totalTestCases}
                </p>
                <p className="text-xs text-gray-500">Total Test Cases</p>
              </div>
            </div>
          </div>
          <div className="card p-4">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-lg bg-violet-500/20 flex items-center justify-center">
                <Brain className="h-5 w-5 text-violet-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">
                  {aiProjects.length}
                </p>
                <p className="text-xs text-gray-500">QA AI Projects</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Project Cards */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <div key={i} className="card p-6 animate-pulse">
              <div className="h-6 bg-gray-200 rounded w-3/4 mb-4" />
              <div className="h-4 bg-gray-100 rounded w-1/2 mb-3" />
              <div className="h-20 bg-gray-50 rounded" />
            </div>
          ))}
        </div>
      ) : totalProjects === 0 ? (
        <div className="card p-16 text-center animate-fade-in-up">
          <div className="h-16 w-16 mx-auto rounded-2xl bg-gradient-to-br from-emerald-500/20 to-teal-500/20 flex items-center justify-center mb-4">
            <FlaskConical className="h-8 w-8 text-emerald-400" />
          </div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            No QA projects yet
          </h3>
          <p className="text-gray-500 mb-6 max-w-md mx-auto">
            Use <strong>New QA AI</strong> for AI-powered instant analysis, or{" "}
            <strong>New QA Analysis</strong> to link a meeting transcript.
          </p>
          <div className="flex items-center justify-center gap-3">
            <Link
              href="/qa-ai"
              className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-purple-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 hover:shadow-xl transition-all"
            >
              <Brain className="h-4 w-4" />
              New QA AI
            </Link>
            <Link
              href="/qa/new"
              className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-emerald-500/25 hover:shadow-xl transition-all"
            >
              <Plus className="h-4 w-4" />
              New QA Analysis
            </Link>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* ── QA AI Projects (from localStorage) ── */}
          {aiProjects.map((project, i) => {
            // Compute live execution stats from test case statuses
            const aiPassed = project.categories.reduce(
              (s, c) => s + c.cases.filter((t) => t.status === "passed").length,
              0,
            );
            const aiFailed = project.categories.reduce(
              (s, c) => s + c.cases.filter((t) => t.status === "failed").length,
              0,
            );
            const aiBlocked = project.categories.reduce(
              (s, c) =>
                s + c.cases.filter((t) => t.status === "blocked").length,
              0,
            );
            const aiSkipped = project.categories.reduce(
              (s, c) =>
                s + c.cases.filter((t) => t.status === "skipped").length,
              0,
            );
            const aiTotal = project.stats.test_cases;
            const aiPending =
              aiTotal - aiPassed - aiFailed - aiBlocked - aiSkipped;
            const aiDone = aiPassed + aiFailed + aiBlocked + aiSkipped;
            const aiProgress = aiTotal > 0 ? (aiDone / aiTotal) * 100 : 0;
            const aiPassRate = aiTotal > 0 ? (aiPassed / aiTotal) * 100 : 0;

            return (
              <div
                key={project.id}
                className="card p-6 hover:border-violet-400/40 transition-all duration-300 group cursor-pointer animate-fade-in-up"
                style={{ animationDelay: `${i * 100}ms` }}
                onClick={() => router.push(`/qa-ai?view=${project.id}`)}
              >
                {/* Header — badge only difference from QA Analysis */}
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-lg font-semibold text-gray-900 truncate group-hover:text-violet-600 transition-colors">
                      {project.name}
                    </h3>
                    <p className="text-xs text-gray-400 mt-0.5">
                      v1.0 · {new Date(project.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <span className="flex items-center gap-1 text-xs px-2.5 py-1 rounded-full bg-violet-100 text-violet-700 border border-violet-200 font-semibold shrink-0 ml-2">
                    <Brain className="h-3 w-3" />
                    QA AI
                  </span>
                </div>

                {/* Description (mode + category summary) */}
                <p className="text-sm text-gray-500 mb-4 line-clamp-2">
                  {project.categories.length > 0
                    ? project.categories.map((c) => c.label).join(" · ")
                    : `${project.mode} mode analysis`}
                </p>

                {/* Progress bar */}
                <div className="mb-4">
                  <div className="flex justify-between text-xs text-gray-400 mb-1.5">
                    <span>Progress</span>
                    <span>{aiProgress.toFixed(0)}%</span>
                  </div>
                  <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-violet-500 to-purple-400 rounded-full transition-all duration-500"
                      style={{ width: `${aiProgress}%` }}
                    />
                  </div>
                </div>

                {/* 4-col stats — same as QA Analysis */}
                <div className="grid grid-cols-4 gap-2 text-center">
                  <div>
                    <p className="text-lg font-bold text-emerald-400">
                      {aiPassed}
                    </p>
                    <p className="text-[10px] text-gray-400">Passed</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-red-400">{aiFailed}</p>
                    <p className="text-[10px] text-gray-400">Failed</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-amber-400">
                      {aiBlocked}
                    </p>
                    <p className="text-[10px] text-gray-400">Blocked</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-gray-400">
                      {aiPending}
                    </p>
                    <p className="text-[10px] text-gray-400">Pending</p>
                  </div>
                </div>

                {/* Footer — same as QA Analysis */}
                <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-100">
                  <span className="text-xs text-gray-400">
                    {aiTotal} test cases · {aiPassRate.toFixed(1)}% pass rate
                  </span>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setDeleteAiTarget(project);
                      }}
                      className="p-1.5 rounded-lg text-gray-400 hover:text-red-500 hover:bg-red-50 transition-all"
                      title="Delete project"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                    <ArrowRight className="h-4 w-4 text-gray-400 group-hover:text-violet-600 transition-all group-hover:translate-x-1" />
                  </div>
                </div>
              </div>
            );
          })}

          {/* ── QA Analysis Projects (from backend) ── */}
          {projects.map((project, i) => {
            const statusCfg =
              statusConfig[project.status] || statusConfig.draft;
            const StatusIcon = statusCfg.icon;
            const progressPct =
              project.total_cases > 0
                ? ((project.total_cases - project.not_tested) /
                    project.total_cases) *
                  100
                : 0;

            return (
              <div
                key={project.id}
                className="card p-6 hover:border-emerald-500/30 transition-all duration-300 group cursor-pointer animate-fade-in-up"
                style={{ animationDelay: `${(i + aiProjects.length) * 100}ms` }}
                onClick={() => router.push(`/qa/${project.id}`)}
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-lg font-semibold text-gray-900 truncate group-hover:text-emerald-600 transition-colors">
                      {project.name}
                    </h3>
                    <p className="text-xs text-gray-400 mt-0.5">
                      v{project.version} ·{" "}
                      {new Date(project.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0 ml-2">
                    {/* QA Analysis badge */}
                    <span className="flex items-center gap-1 text-xs px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-700 border border-emerald-200 font-semibold">
                      <FlaskConical className="h-3 w-3" />
                      QA Analysis
                    </span>
                    <span
                      className={cn(
                        "flex items-center gap-1.5 text-xs px-2 py-1 rounded-full",
                        statusCfg.color,
                      )}
                    >
                      <StatusIcon className="h-3 w-3" />
                      {statusCfg.label}
                    </span>
                  </div>
                </div>

                {project.description && (
                  <p className="text-sm text-gray-500 mb-4 line-clamp-2">
                    {project.description}
                  </p>
                )}

                <div className="mb-4">
                  <div className="flex justify-between text-xs text-gray-400 mb-1.5">
                    <span>Progress</span>
                    <span>{progressPct.toFixed(0)}%</span>
                  </div>
                  <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-emerald-500 to-teal-400 rounded-full transition-all duration-500"
                      style={{ width: `${progressPct}%` }}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-4 gap-2 text-center">
                  <div>
                    <p className="text-lg font-bold text-emerald-400">
                      {project.passed}
                    </p>
                    <p className="text-[10px] text-gray-400">Passed</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-red-400">
                      {project.failed}
                    </p>
                    <p className="text-[10px] text-gray-400">Failed</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-amber-400">
                      {project.blocked}
                    </p>
                    <p className="text-[10px] text-gray-400">Blocked</p>
                  </div>
                  <div>
                    <p className="text-lg font-bold text-gray-400">
                      {project.not_tested}
                    </p>
                    <p className="text-[10px] text-gray-400">Pending</p>
                  </div>
                </div>

                <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-100">
                  <span className="text-xs text-gray-400">
                    {project.total_cases} test cases ·{" "}
                    {project.pass_rate.toFixed(1)}% pass rate
                  </span>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setEditTarget(project);
                      }}
                      className="p-1.5 rounded-lg text-gray-400 hover:text-emerald-600 hover:bg-emerald-50 transition-all"
                      title="Edit project"
                    >
                      <Pencil className="h-3.5 w-3.5" />
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setDeleteTarget(project);
                      }}
                      className="p-1.5 rounded-lg text-gray-400 hover:text-red-500 hover:bg-red-50 transition-all"
                      title="Delete project"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                    <ArrowRight className="h-4 w-4 text-gray-400 group-hover:text-emerald-600 transition-all group-hover:translate-x-1" />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Edit QA Project Modal */}
      {editTarget && (
        <EditModal
          title="Edit QA Project"
          subtitle={editTarget.name}
          accentColor="emerald"
          fields={[
            {
              label: "Project Name",
              name: "name",
              value: editTarget.name,
              required: true,
              placeholder: "e.g., E-Commerce Checkout QA",
            },
            {
              label: "Version",
              name: "version",
              value: editTarget.version,
              placeholder: "e.g., 1.0.0",
            },
            {
              label: "Description",
              name: "description",
              value: editTarget.description ?? "",
              multiline: true,
              placeholder: "Brief description of what's being tested...",
            },
            {
              label: "Status",
              name: "status",
              value: editTarget.status,
              type: "select",
              options: [
                { label: "Draft", value: "draft" },
                { label: "In Progress", value: "in_progress" },
                { label: "Completed", value: "completed" },
                { label: "Archived", value: "archived" },
              ],
            },
          ]}
          onSave={handleSaveEdit}
          onClose={() => setEditTarget(null)}
        />
      )}

      {/* Delete QA Analysis Confirm */}
      {deleteTarget && (
        <ConfirmModal
          title="Delete QA Project?"
          message={`This will permanently delete "${deleteTarget.name}" and all its test cases. This cannot be undone.`}
          confirmLabel="Delete Project"
          onConfirm={handleConfirmDelete}
          onClose={() => setDeleteTarget(null)}
        />
      )}

      {/* Delete QA AI Confirm */}
      {deleteAiTarget && (
        <ConfirmModal
          title="Delete QA AI Project?"
          message={`This will permanently delete "${deleteAiTarget.name}" from your local storage. This cannot be undone.`}
          confirmLabel="Delete Project"
          onConfirm={handleConfirmDeleteAi}
          onClose={() => setDeleteAiTarget(null)}
        />
      )}
    </div>
  );
}
