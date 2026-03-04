"use client";

import { useState, useEffect, useRef } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  SkipForward,
  Clock,
  Camera,
  ChevronDown,
  ChevronUp,
  Loader2,
  Send,
  Eye,
  Zap,
  Target,
  RefreshCw,
  BarChart3,
  Shield,
  Sparkles,
  FileText,
  ImageIcon,
  Trash2,
} from "lucide-react";
import { cn } from "@/lib/utils";
import {
  getQAProject,
  getTestCases,
  updateTestCase,
  uploadAttachment,
  deleteAttachment,
} from "@/lib/api";
import type {
  QAProject,
  TestCase,
  TestCaseUpdate,
  TestCaseAttachment,
} from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const statusActions = [
  {
    status: "passed",
    label: "Pass",
    icon: CheckCircle2,
    color: "bg-emerald-600 hover:bg-emerald-500",
    textColor: "text-emerald-400",
  },
  {
    status: "failed",
    label: "Fail",
    icon: XCircle,
    color: "bg-red-600 hover:bg-red-500",
    textColor: "text-red-400",
  },
  {
    status: "blocked",
    label: "Block",
    icon: AlertTriangle,
    color: "bg-amber-600 hover:bg-amber-500",
    textColor: "text-amber-400",
  },
  {
    status: "skipped",
    label: "Skip",
    icon: SkipForward,
    color: "bg-blue-600 hover:bg-blue-500",
    textColor: "text-blue-400",
  },
];

const categoryIcons: Record<string, any> = {
  ui: Eye,
  api: Zap,
  e2e: Target,
  workflow: RefreshCw,
  performance: BarChart3,
  security: Shield,
  integration: Sparkles,
  regression: FileText,
};

export default function CategoryPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.id as string;
  const category = params.category as string;
  const fileRef = useRef<HTMLInputElement>(null);

  const [project, setProject] = useState<QAProject | null>(null);
  const [cases, setCases] = useState<TestCase[]>([]);
  const [loading, setLoading] = useState(true);
  const [expandedCase, setExpandedCase] = useState<string | null>(null);
  const [updating, setUpdating] = useState<string | null>(null);
  const [uploading, setUploading] = useState<string | null>(null);
  const [editNotes, setEditNotes] = useState<Record<string, string>>({});
  const [editActual, setEditActual] = useState<Record<string, string>>({});

  useEffect(() => {
    loadData();
  }, [projectId, category]);

  async function loadData() {
    try {
      const [proj, res] = await Promise.all([
        getQAProject(projectId),
        getTestCases(projectId, { category }),
      ]);
      setProject(proj);
      setCases(res.test_cases);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  async function handleStatusUpdate(caseId: string, status: string) {
    setUpdating(caseId);
    try {
      const data: TestCaseUpdate = { status: status as any };
      if (editActual[caseId]) data.actual_result = editActual[caseId];
      if (editNotes[caseId]) data.tester_notes = editNotes[caseId];

      const updated = await updateTestCase(projectId, caseId, data);
      setCases((prev) => prev.map((c) => (c.id === caseId ? updated : c)));

      // Auto-expand next untested case
      const currentIdx = cases.findIndex((c) => c.id === caseId);
      const nextUntested = cases.find(
        (c, i) => i > currentIdx && c.status === "not_tested",
      );
      if (nextUntested) {
        setExpandedCase(nextUntested.id);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setUpdating(null);
    }
  }

  async function handleFileUpload(caseId: string, file: File) {
    setUploading(caseId);
    try {
      const attachment = await uploadAttachment(
        projectId,
        caseId,
        file,
        "Screenshot",
      );
      setCases((prev) =>
        prev.map((c) =>
          c.id === caseId
            ? { ...c, attachments: [...(c.attachments || []), attachment] }
            : c,
        ),
      );
    } catch (err) {
      console.error(err);
    } finally {
      setUploading(null);
    }
  }

  async function handleDeleteAttachment(caseId: string, attachmentId: string) {
    try {
      await deleteAttachment(projectId, caseId, attachmentId);
      setCases((prev) =>
        prev.map((c) =>
          c.id === caseId
            ? {
                ...c,
                attachments: c.attachments.filter((a) => a.id !== attachmentId),
              }
            : c,
        ),
      );
    } catch (err) {
      console.error(err);
    }
  }

  const CatIcon = categoryIcons[category] || FileText;
  const tested = cases.filter(
    (c) => c.status !== "not_tested" && c.status !== "in_progress",
  ).length;
  const passed = cases.filter((c) => c.status === "passed").length;
  const total = cases.length;
  const progress = total > 0 ? (tested / total) * 100 : 0;

  if (loading) {
    return (
      <div className="min-h-screen p-8 flex items-center justify-center">
        <Loader2 className="h-8 w-8 text-emerald-400 animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen p-8">
      {/* Header */}
      <div className="flex items-center gap-4 mb-6 animate-fade-in">
        <button
          onClick={() => router.push(`/qa/${projectId}`)}
          className="p-2 rounded-lg text-gray-400 hover:text-gray-700 hover:bg-gray-100 transition-all"
        >
          <ArrowLeft className="h-5 w-5" />
        </button>
        <div className="h-10 w-10 rounded-lg bg-gradient-to-br from-emerald-500 to-teal-500 flex items-center justify-center">
          <CatIcon className="h-5 w-5 text-white" />
        </div>
        <div>
          <h1 className="text-xl font-bold text-gray-900 capitalize">
            {category} Testing
          </h1>
          <p className="text-sm text-gray-500">
            {project?.name} · {tested}/{total} completed · {passed} passed
          </p>
        </div>
      </div>

      {/* Progress */}
      <div className="card p-4 mb-6 animate-fade-in-up">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm text-gray-500">Category Progress</span>
          <span className="text-sm font-bold text-emerald-600">
            {progress.toFixed(0)}%
          </span>
        </div>
        <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-emerald-500 to-teal-400 rounded-full transition-all duration-700"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {/* Test Cases */}
      <div className="space-y-3">
        {cases.map((tc, i) => {
          const isExpanded = expandedCase === tc.id;
          const statusIcon = {
            passed: <CheckCircle2 className="h-5 w-5 text-emerald-400" />,
            failed: <XCircle className="h-5 w-5 text-red-400" />,
            blocked: <AlertTriangle className="h-5 w-5 text-amber-400" />,
            skipped: <SkipForward className="h-5 w-5 text-blue-400" />,
            in_progress: (
              <Loader2 className="h-5 w-5 text-primary-400 animate-spin" />
            ),
            not_tested: <Clock className="h-5 w-5 text-gray-400" />,
          }[tc.status] || <Clock className="h-5 w-5 text-gray-400" />;

          return (
            <div
              key={tc.id}
              className={cn(
                "card transition-all duration-300 animate-fade-in-up",
                isExpanded ? "border-emerald-500/30" : "",
                tc.status === "passed" && "border-l-2 border-l-emerald-500",
                tc.status === "failed" && "border-l-2 border-l-red-500",
                tc.status === "blocked" && "border-l-2 border-l-amber-500",
              )}
              style={{ animationDelay: `${i * 50}ms` }}
            >
              {/* Header row */}
              <div
                className="flex items-center gap-3 p-4 cursor-pointer"
                onClick={() => setExpandedCase(isExpanded ? null : tc.id)}
              >
                {statusIcon}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono text-gray-400">
                      {tc.tc_number}
                    </span>
                    <span
                      className={cn(
                        "text-[10px] px-1.5 py-0.5 rounded",
                        tc.severity === "critical"
                          ? "bg-red-50 text-red-600"
                          : tc.severity === "high"
                            ? "bg-amber-50 text-amber-600"
                            : tc.severity === "medium"
                              ? "bg-blue-50 text-blue-600"
                              : "bg-gray-100 text-gray-500",
                      )}
                    >
                      {tc.severity}
                    </span>
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-gray-100 text-gray-500">
                      {tc.priority.toUpperCase()}
                    </span>
                  </div>
                  <h4 className="text-sm font-medium text-gray-900 mt-0.5 truncate">
                    {tc.title}
                  </h4>
                </div>
                {isExpanded ? (
                  <ChevronUp className="h-4 w-4 text-gray-400" />
                ) : (
                  <ChevronDown className="h-4 w-4 text-gray-400" />
                )}
              </div>

              {/* Expanded content */}
              {isExpanded && (
                <div className="px-4 pb-4 space-y-4 border-t border-gray-100 pt-4">
                  {tc.description && (
                    <div>
                      <p className="text-xs font-medium text-gray-500 mb-1">
                        Description
                      </p>
                      <p className="text-sm text-gray-700">{tc.description}</p>
                    </div>
                  )}
                  {tc.preconditions && (
                    <div>
                      <p className="text-xs font-medium text-gray-500 mb-1">
                        Preconditions
                      </p>
                      <p className="text-sm text-gray-700">
                        {tc.preconditions}
                      </p>
                    </div>
                  )}
                  {tc.test_steps && tc.test_steps.length > 0 && (
                    <div>
                      <p className="text-xs font-medium text-gray-500 mb-2">
                        Test Steps
                      </p>
                      <div className="space-y-2">
                        {tc.test_steps.map((step: any, si: number) => (
                          <div key={si} className="flex gap-3 text-sm">
                            <span className="flex-shrink-0 h-6 w-6 rounded-full bg-gray-100 text-gray-600 flex items-center justify-center text-xs font-medium">
                              {step.step_number}
                            </span>
                            <div>
                              <p className="text-gray-900">{step.action}</p>
                              <p className="text-xs text-emerald-600 mt-0.5">
                                Expected: {step.expected}
                              </p>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  {tc.expected_result && (
                    <div>
                      <p className="text-xs font-medium text-gray-500 mb-1">
                        Expected Result
                      </p>
                      <p className="text-sm text-emerald-600">
                        {tc.expected_result}
                      </p>
                    </div>
                  )}

                  {/* Actual Result Input */}
                  <div>
                    <p className="text-xs font-medium text-gray-500 mb-1">
                      Actual Result
                    </p>
                    <textarea
                      value={editActual[tc.id] ?? tc.actual_result ?? ""}
                      onChange={(e) =>
                        setEditActual({
                          ...editActual,
                          [tc.id]: e.target.value,
                        })
                      }
                      rows={2}
                      placeholder="Describe what actually happened..."
                      className="input resize-none"
                    />
                  </div>

                  {/* Tester Notes */}
                  <div>
                    <p className="text-xs font-medium text-gray-500 mb-1">
                      Tester Notes
                    </p>
                    <textarea
                      value={editNotes[tc.id] ?? tc.tester_notes ?? ""}
                      onChange={(e) =>
                        setEditNotes({ ...editNotes, [tc.id]: e.target.value })
                      }
                      rows={2}
                      placeholder="Add any notes..."
                      className="input resize-none"
                    />
                  </div>

                  {/* Attachments */}
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <p className="text-xs font-medium text-gray-500">
                        Screenshots
                      </p>
                      <button
                        onClick={() => {
                          const inp = document.createElement("input");
                          inp.type = "file";
                          inp.accept = "image/*";
                          inp.onchange = (e: any) => {
                            const file = e.target.files?.[0];
                            if (file) handleFileUpload(tc.id, file);
                          };
                          inp.click();
                        }}
                        className="flex items-center gap-1.5 text-xs text-emerald-600 hover:text-emerald-500 transition-colors"
                      >
                        {uploading === tc.id ? (
                          <Loader2 className="h-3 w-3 animate-spin" />
                        ) : (
                          <Camera className="h-3 w-3" />
                        )}
                        Add Screenshot
                      </button>
                    </div>
                    {tc.attachments && tc.attachments.length > 0 && (
                      <div className="grid grid-cols-3 gap-2">
                        {tc.attachments.map((att) => (
                          <div
                            key={att.id}
                            className="relative group rounded-lg overflow-hidden border border-gray-200"
                          >
                            <img
                              src={`${API_BASE}${att.file_url}`}
                              alt={att.filename}
                              className="w-full h-20 object-cover"
                            />
                            <button
                              onClick={() =>
                                handleDeleteAttachment(tc.id, att.id)
                              }
                              className="absolute top-1 right-1 p-1 rounded bg-black/50 text-white opacity-0 group-hover:opacity-100 transition-opacity"
                            >
                              <Trash2 className="h-3 w-3" />
                            </button>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Action Buttons */}
                  <div className="flex gap-2 pt-2">
                    {statusActions.map((action) => {
                      const Icon = action.icon;
                      const isActive = tc.status === action.status;
                      return (
                        <button
                          key={action.status}
                          onClick={() =>
                            handleStatusUpdate(tc.id, action.status)
                          }
                          disabled={updating === tc.id}
                          className={cn(
                            "flex items-center gap-1.5 rounded-lg px-4 py-2 text-sm font-medium text-white transition-all",
                            isActive
                              ? `${action.color} ring-2 ring-white/20`
                              : `${action.color} opacity-70 hover:opacity-100`,
                          )}
                        >
                          {updating === tc.id ? (
                            <Loader2 className="h-4 w-4 animate-spin" />
                          ) : (
                            <Icon className="h-4 w-4" />
                          )}
                          {action.label}
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
