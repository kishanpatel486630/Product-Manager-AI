"use client";

import { useState, useRef, useEffect, useCallback, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  Brain,
  ArrowLeft,
  FileText,
  Send,
  Loader2,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  RotateCcw,
  Copy,
  Check,
  ChevronDown,
  ChevronUp,
  Globe,
  Thermometer,
  MessageSquare,
  X,
  FlaskConical,
  Bug,
  Shield,
  Zap,
  FileUp,
  Eye,
  Target,
  BarChart3,
  RefreshCw,
  ChevronRight,
  Smartphone,
  Database,
  GitMerge,
  ClipboardCheck,
  GitFork,
  UserCheck,
  HardDrive,
  Plus,
  Clock,
  XCircle,
  MinusCircle,
  SkipForward,
  PartyPopper,
  Camera,
  StickyNote,
  Pencil,
  Trash2,
} from "lucide-react";
import { cn } from "@/lib/utils";
import {
  qaAiAnalyze,
  qaAiChat,
  qaAiUploadFile,
  qaAiUploadText,
  qaAiHealth,
  type QAAiAnalyzeResponse,
  type QAAiChatResponse,
} from "@/lib/qaAiApi";
import {
  parseQAAiResponse,
  saveQAAiProject,
  getQAAiProject,
  updateQAAiTestCase,
  addQAAiTestCase,
  type QAAiStoredProject,
  type QAAiCategory,
  type QAAiTestCase,
} from "@/lib/qaAiStorage";

// ── Types ────────────────────────────────────────────────────────────

type AnalysisMode = "spec" | "bug" | "security" | "api" | "custom";
type Language = "english" | "hindi" | "gujarati";
type PlatformType = "web" | "mobile_android" | "mobile_ios" | "mobile_both" | "desktop" | "cross_platform" | "api_only";
type TCStatus = "pending" | "passed" | "failed" | "blocked" | "skipped";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
}

// ── Status config ─────────────────────────────────────────────────────

const STATUS_CONFIG: Record<
  TCStatus,
  {
    label: string;
    color: string;
    bg: string;
    activeBg: string;
    icon: React.ComponentType<{ className?: string }>;
  }
> = {
  pending: {
    label: "Pending",
    color: "text-gray-500",
    bg: "bg-gray-100 border-gray-200 text-gray-500",
    activeBg: "bg-gray-200 border-gray-300 text-gray-700",
    icon: Clock,
  },
  passed: {
    label: "Pass",
    color: "text-emerald-600",
    bg: "bg-emerald-500 text-white border-emerald-500",
    activeBg:
      "bg-emerald-600 text-white border-emerald-600 ring-2 ring-emerald-300",
    icon: CheckCircle2,
  },
  failed: {
    label: "Fail",
    color: "text-red-600",
    bg: "bg-red-500 text-white border-red-500",
    activeBg: "bg-red-600 text-white border-red-600 ring-2 ring-red-300",
    icon: XCircle,
  },
  blocked: {
    label: "Block",
    color: "text-amber-600",
    bg: "bg-amber-500 text-white border-amber-500",
    activeBg: "bg-amber-600 text-white border-amber-600 ring-2 ring-amber-300",
    icon: MinusCircle,
  },
  skipped: {
    label: "Skip",
    color: "text-blue-500",
    bg: "bg-blue-500 text-white border-blue-500",
    activeBg: "bg-blue-600 text-white border-blue-600 ring-2 ring-blue-300",
    icon: SkipForward,
  },
};

// ── Category icon map ─────────────────────────────────────────────────

const categoryIconMap: Record<
  string,
  React.ComponentType<{ className?: string }>
> = {
  ui: Eye,
  api: Zap,
  security: Shield,
  performance: BarChart3,
  data: Database,
  e2e: Target,
  regression: RefreshCw,
  mobile: Smartphone,
  integration: GitMerge,
  workflow: GitFork,
  database: HardDrive,
  accessibility: UserCheck,
};

// Fallback colors for categories (in case stored data is missing colors)
const categoryColorMap: Record<string, string> = {
  ui: "from-blue-500 to-cyan-500",
  api: "from-purple-500 to-violet-500",
  security: "from-red-500 to-rose-600",
  performance: "from-pink-500 to-rose-500",
  data: "from-teal-500 to-cyan-500",
  e2e: "from-emerald-500 to-green-500",
  regression: "from-indigo-500 to-blue-500",
  mobile: "from-amber-500 to-orange-500",
  integration: "from-violet-500 to-purple-500",
  workflow: "from-indigo-500 to-blue-600",
  database: "from-amber-600 to-orange-500",
  accessibility: "from-green-500 to-emerald-600",
};

// ── Priority badge ────────────────────────────────────────────────────

function PriorityBadge({ priority }: { priority: string }) {
  const map: Record<string, string> = {
    CRITICAL: "bg-red-100 text-red-700 border border-red-200",
    HIGH: "bg-orange-100 text-orange-700 border border-orange-200",
    MEDIUM: "bg-yellow-100 text-yellow-700 border border-yellow-200",
    LOW: "bg-green-100 text-green-700 border border-green-200",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wide",
        map[priority] ?? "bg-gray-100 text-gray-600 border border-gray-200",
      )}
    >
      {priority}
    </span>
  );
}

// ── Status pill ───────────────────────────────────────────────────────

function StatusPill({ status }: { status: TCStatus }) {
  const cfg = STATUS_CONFIG[status];
  const Icon = cfg.icon;
  const isActive = status !== "pending";
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold border",
        isActive ? cfg.activeBg : "bg-gray-100 border-gray-200 text-gray-400",
      )}
    >
      <Icon className="h-3 w-3" />
      {cfg.label}
    </span>
  );
}

// ── Test Case Row (with runner controls) ─────────────────────────────

interface TestCaseRowProps {
  tc: QAAiTestCase;
  projectId: string;
  categoryId: string;
  onUpdate: (
    tcId: string,
    updates: Partial<Pick<QAAiTestCase, "status" | "actualResult" | "notes">>,
  ) => void;
  onDelete?: (tcId: string) => void;
}

function TestCaseRow({
  tc,
  projectId,
  categoryId,
  onUpdate,
  onDelete,
}: TestCaseRowProps) {
  const [open, setOpen] = useState(false);
  const [actualResult, setActualResult] = useState(tc.actualResult ?? "");
  const [notes, setNotes] = useState(tc.notes ?? "");
  const status: TCStatus = (tc.status as TCStatus) ?? "pending";
  const cfg = STATUS_CONFIG[status];

  function handleStatus(s: TCStatus) {
    onUpdate(tc.id, { status: s });
  }

  function handleSaveResult() {
    onUpdate(tc.id, { actualResult, notes });
  }

  return (
    <div
      className={cn(
        "border rounded-xl overflow-hidden transition-all",
        status === "passed"
          ? "border-emerald-200 bg-emerald-50/30"
          : status === "failed"
            ? "border-red-200 bg-red-50/20"
            : status === "blocked"
              ? "border-amber-200 bg-amber-50/20"
              : status === "skipped"
                ? "border-blue-200 bg-blue-50/20"
                : "border-gray-100 bg-white",
      )}
    >
      {/* Header row */}
      <div className="flex items-center justify-between px-4 py-3 gap-2">
        {/* Left: status icon + id + title */}
        <button
          onClick={() => setOpen(!open)}
          className="flex items-center gap-3 min-w-0 flex-1 text-left"
        >
          <cfg.icon className={cn("h-4 w-4 shrink-0", cfg.color)} />
          <span className="text-xs font-bold text-violet-600 font-mono shrink-0">
            {tc.id}
          </span>
          <span className="text-sm font-medium text-gray-800 truncate">
            {tc.title}
          </span>
        </button>

        {/* Right: priority + status + action buttons */}
        <div className="flex items-center gap-1.5 shrink-0">
          <PriorityBadge priority={tc.priority} />
          <StatusPill status={status} />

          {/* Pass / Fail / Block / Skip quick buttons */}
          <div className="hidden sm:flex items-center gap-1 ml-1 border-l border-gray-200 pl-2">
            {(["passed", "failed", "blocked", "skipped"] as TCStatus[]).map(
              (s) => {
                const c = STATUS_CONFIG[s];
                const Icon = c.icon;
                return (
                  <button
                    key={s}
                    onClick={() => handleStatus(s)}
                    title={c.label}
                    className={cn(
                      "p-1.5 rounded-lg transition-all text-xs font-semibold border",
                      status === s ? c.activeBg : c.bg,
                    )}
                  >
                    <Icon className="h-3.5 w-3.5" />
                  </button>
                );
              },
            )}
          </div>

          {onDelete && (
            <button
              onClick={() => onDelete(tc.id)}
              className="p-1 text-gray-300 hover:text-red-500 transition-all"
              title="Remove test case"
            >
              <Trash2 className="h-3.5 w-3.5" />
            </button>
          )}

          <button
            onClick={() => setOpen(!open)}
            className="p-1 text-gray-400 hover:text-gray-600 transition-all"
          >
            {open ? (
              <ChevronUp className="h-3.5 w-3.5" />
            ) : (
              <ChevronDown className="h-3.5 w-3.5" />
            )}
          </button>
        </div>
      </div>

      {/* Mobile status buttons */}
      <div className="sm:hidden flex items-center gap-1 px-4 pb-2">
        {(["passed", "failed", "blocked", "skipped"] as TCStatus[]).map((s) => {
          const c = STATUS_CONFIG[s];
          const Icon = c.icon;
          return (
            <button
              key={s}
              onClick={() => handleStatus(s)}
              className={cn(
                "flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-semibold border transition-all",
                status === s ? c.activeBg : c.bg,
              )}
            >
              <Icon className="h-3 w-3" />
              {c.label}
            </button>
          );
        })}
      </div>

      {/* Expanded detail */}
      {open && (
        <div className="px-4 pb-4 pt-2 space-y-4 border-t border-gray-100 bg-white/70">
          {/* Static fields */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {tc.description && (
              <div>
                <p className="text-[10px] font-semibold text-gray-400 uppercase tracking-wide mb-1">
                  Description
                </p>
                <p className="text-sm text-gray-700">{tc.description}</p>
              </div>
            )}
            {tc.expected && (
              <div>
                <p className="text-[10px] font-semibold text-gray-400 uppercase tracking-wide mb-1 flex items-center gap-1">
                  <CheckCircle2 className="h-3 w-3 text-emerald-500" /> Expected
                  Result
                </p>
                <p className="text-sm text-emerald-700">{tc.expected}</p>
              </div>
            )}
          </div>

          {tc.steps && (
            <div>
              <p className="text-[10px] font-semibold text-gray-400 uppercase tracking-wide mb-1">
                Test Steps
              </p>
              <div className="bg-gray-50 rounded-lg p-3">
                {tc.steps
                  .split(/\d+\.\s+/)
                  .filter(Boolean)
                  .map((step, i) => (
                    <div
                      key={i}
                      className="flex items-start gap-2 mb-1 last:mb-0"
                    >
                      <span className="flex-shrink-0 h-5 w-5 rounded-full bg-violet-100 text-violet-700 text-[10px] font-bold flex items-center justify-center mt-0.5">
                        {i + 1}
                      </span>
                      <p className="text-sm text-gray-700">{step.trim()}</p>
                    </div>
                  ))}
                {!tc.steps.match(/\d+\.\s+/) && (
                  <p className="text-sm text-gray-700">{tc.steps}</p>
                )}
              </div>
            </div>
          )}

          {/* Actual Result textarea */}
          <div>
            <label className="text-[10px] font-semibold text-gray-400 uppercase tracking-wide mb-1 flex items-center gap-1">
              <Camera className="h-3 w-3 text-gray-400" /> Actual Result
            </label>
            <textarea
              rows={2}
              value={actualResult}
              onChange={(e) => setActualResult(e.target.value)}
              placeholder="Describe what actually happened..."
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 text-gray-700 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-violet-400 focus:border-transparent resize-none bg-white"
            />
          </div>

          {/* Notes textarea */}
          <div>
            <label className="text-[10px] font-semibold text-gray-400 uppercase tracking-wide mb-1 flex items-center gap-1">
              <StickyNote className="h-3 w-3 text-gray-400" /> Tester Notes
            </label>
            <textarea
              rows={2}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Add any notes..."
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 text-gray-700 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-violet-400 focus:border-transparent resize-none bg-white"
            />
          </div>

          {/* Save + status buttons (full row) */}
          <div className="flex items-center justify-between gap-3 pt-1">
            <div className="flex gap-2 flex-wrap">
              {(["passed", "failed", "blocked", "skipped"] as TCStatus[]).map(
                (s) => {
                  const c = STATUS_CONFIG[s];
                  const Icon = c.icon;
                  return (
                    <button
                      key={s}
                      onClick={() => handleStatus(s)}
                      className={cn(
                        "flex items-center gap-1.5 px-4 py-2 rounded-xl text-sm font-bold border-2 transition-all",
                        status === s ? c.activeBg : c.bg,
                      )}
                    >
                      <Icon className="h-4 w-4" />
                      {c.label}
                    </button>
                  );
                },
              )}
            </div>
            <button
              onClick={handleSaveResult}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-violet-600 text-white text-sm font-semibold shadow hover:bg-violet-700 transition-all"
            >
              <Check className="h-4 w-4" />
              Save
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

// ── Add Test Case Form ─────────────────────────────────────────────────

interface AddTestCaseFormProps {
  categoryId: string;
  prefix: string;
  existingCount: number;
  onAdd: (tc: QAAiTestCase) => void;
  onClose: () => void;
}

function AddTestCaseForm({
  categoryId,
  prefix,
  existingCount,
  onAdd,
  onClose,
}: AddTestCaseFormProps) {
  const [title, setTitle] = useState("");
  const [priority, setPriority] = useState<
    "CRITICAL" | "HIGH" | "MEDIUM" | "LOW"
  >("MEDIUM");
  const [description, setDescription] = useState("");
  const [steps, setSteps] = useState("");
  const [expected, setExpected] = useState("");

  function handleSubmit() {
    if (!title.trim()) return;
    const num = String(existingCount + 1).padStart(3, "0");
    const tc: QAAiTestCase = {
      id: `${prefix}-${num}`,
      title: title.trim(),
      priority,
      description: description.trim() || undefined,
      steps: steps.trim() || undefined,
      expected: expected.trim() || undefined,
      status: "pending",
    };
    onAdd(tc);
    onClose();
  }

  return (
    <div className="border-2 border-violet-200 rounded-xl p-4 bg-violet-50/40 space-y-3 animate-fade-in-up">
      <div className="flex items-center justify-between">
        <p className="text-sm font-bold text-violet-700 flex items-center gap-2">
          <Plus className="h-4 w-4" /> Add Test Case
        </p>
        <button
          onClick={onClose}
          className="p-1 text-gray-400 hover:text-gray-600"
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
        <div className="md:col-span-3">
          <label className="text-[10px] font-semibold text-gray-500 uppercase tracking-wide">
            Title *
          </label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. Verify login with valid credentials"
            className="w-full mt-0.5 text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-400 bg-white"
          />
        </div>
        <div>
          <label className="text-[10px] font-semibold text-gray-500 uppercase tracking-wide">
            Priority
          </label>
          <select
            value={priority}
            onChange={(e) => setPriority(e.target.value as typeof priority)}
            className="w-full mt-0.5 text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-400 bg-white"
          >
            <option value="CRITICAL">Critical</option>
            <option value="HIGH">High</option>
            <option value="MEDIUM">Medium</option>
            <option value="LOW">Low</option>
          </select>
        </div>
      </div>

      <div>
        <label className="text-[10px] font-semibold text-gray-500 uppercase tracking-wide">
          Description
        </label>
        <textarea
          rows={2}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Brief description of what this test verifies"
          className="w-full mt-0.5 text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-400 resize-none bg-white"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div>
          <label className="text-[10px] font-semibold text-gray-500 uppercase tracking-wide">
            Test Steps
          </label>
          <textarea
            rows={3}
            value={steps}
            onChange={(e) => setSteps(e.target.value)}
            placeholder="1. Navigate to login&#10;2. Enter credentials&#10;3. Click submit"
            className="w-full mt-0.5 text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-400 resize-none bg-white"
          />
        </div>
        <div>
          <label className="text-[10px] font-semibold text-gray-500 uppercase tracking-wide">
            Expected Result
          </label>
          <textarea
            rows={3}
            value={expected}
            onChange={(e) => setExpected(e.target.value)}
            placeholder="User is logged in and redirected to dashboard"
            className="w-full mt-0.5 text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-400 resize-none bg-white"
          />
        </div>
      </div>

      <div className="flex justify-end gap-2">
        <button
          onClick={onClose}
          className="px-4 py-2 rounded-lg text-sm text-gray-600 hover:bg-gray-100 transition-all"
        >
          Cancel
        </button>
        <button
          onClick={handleSubmit}
          disabled={!title.trim()}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-violet-600 text-white text-sm font-semibold shadow hover:bg-violet-700 disabled:opacity-50 transition-all"
        >
          <Plus className="h-4 w-4" />
          Add Test Case
        </button>
      </div>
    </div>
  );
}

// ── Category Card (summary tile — click opens detail view) ──────────

interface CategoryCardProps {
  cat: QAAiCategory;
  index: number;
  projectId: string;
  onSelect: (categoryId: string) => void;
}

function CategoryCard({ cat, index, onSelect }: CategoryCardProps) {
  const Icon = categoryIconMap[cat.id] ?? ClipboardCheck;
  const color = cat.color || categoryColorMap[cat.id] || "from-slate-500 to-slate-600";

  const passed = cat.cases.filter((c) => c.status === "passed").length;
  const failed = cat.cases.filter((c) => c.status === "failed").length;
  const blocked = cat.cases.filter((c) => c.status === "blocked").length;
  const skipped = cat.cases.filter((c) => c.status === "skipped").length;
  const done = passed + failed + blocked + skipped;
  const progress = cat.cases.length > 0 ? (done / cat.cases.length) * 100 : 0;
  const passRate =
    cat.cases.length > 0 ? Math.round((passed / cat.cases.length) * 100) : 0;

  return (
    <button
      onClick={() => onSelect(cat.id)}
      className="card p-5 hover:border-violet-400/50 hover:shadow-md hover:-translate-y-0.5 transition-all duration-200 group animate-fade-in-up text-left w-full"
      style={{ animationDelay: `${index * 60}ms` }}
    >
      {/* Header: icon + name + arrow */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-3">
          <div
            className={cn(
              "h-10 w-10 rounded-xl bg-gradient-to-br flex items-center justify-center shrink-0 shadow-sm",
              color,
            )}
          >
            <Icon className="h-5 w-5 text-white" />
          </div>
          <div>
            <h4 className="font-semibold text-gray-800 text-sm leading-tight">
              {cat.label}
            </h4>
            <p className="text-xs text-gray-400 mt-0.5">
              {cat.count} test cases
            </p>
          </div>
        </div>
        <ChevronRight className="h-4 w-4 text-gray-300 group-hover:text-violet-500 group-hover:translate-x-0.5 transition-all" />
      </div>

      {/* Progress bar */}
      <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden mb-2.5">
        <div
          className={cn(
            "h-full rounded-full bg-gradient-to-r transition-all duration-500",
            color,
          )}
          style={{ width: `${progress}%` }}
        />
      </div>

      {/* Stats row */}
      <div className="flex items-center gap-3 text-xs">
        <span className="flex items-center gap-1 text-emerald-500 font-semibold">
          <CheckCircle2 className="h-3 w-3" />
          {passed}
        </span>
        <span className="flex items-center gap-1 text-red-500 font-semibold">
          <XCircle className="h-3 w-3" />
          {failed}
        </span>
        <span className="flex items-center gap-1 text-amber-500 font-semibold">
          <MinusCircle className="h-3 w-3" />
          {blocked}
        </span>
        <span className="flex items-center gap-1 text-blue-400">
          <SkipForward className="h-3 w-3" />
          {skipped}
        </span>
        <span className="ml-auto text-gray-400 font-medium">{passRate}%</span>
      </div>
    </button>
  );
}

// ── Category Detail View (full-page test runner) ──────────────────────

interface CategoryDetailViewProps {
  cat: QAAiCategory;
  projectId: string;
  projectName: string;
  onBack: () => void;
  onUpdate: (
    categoryId: string,
    tcId: string,
    updates: Partial<Pick<QAAiTestCase, "status" | "actualResult" | "notes">>,
  ) => void;
  onAddCase: (categoryId: string, tc: QAAiTestCase) => void;
  onDeleteCase: (categoryId: string, tcId: string) => void;
}

function CategoryDetailView({
  cat,
  projectId,
  projectName,
  onBack,
  onUpdate,
  onAddCase,
  onDeleteCase,
}: CategoryDetailViewProps) {
  const [showAddForm, setShowAddForm] = useState(false);
  const Icon = categoryIconMap[cat.id] ?? ClipboardCheck;
  const color = cat.color || categoryColorMap[cat.id] || "from-slate-500 to-slate-600";

  const passed = cat.cases.filter((c) => c.status === "passed").length;
  const failed = cat.cases.filter((c) => c.status === "failed").length;
  const blocked = cat.cases.filter((c) => c.status === "blocked").length;
  const skipped = cat.cases.filter((c) => c.status === "skipped").length;
  const pending = cat.cases.filter(
    (c) => !c.status || c.status === "pending",
  ).length;
  const done = passed + failed + blocked + skipped;
  const progress =
    cat.cases.length > 0 ? Math.round((done / cat.cases.length) * 100) : 0;

  return (
    <div className="min-h-screen animate-fade-in-up">
      {/* ── Header ── */}
      <div className="flex items-center gap-4 mb-6">
        <button
          onClick={onBack}
          className="p-2 rounded-xl text-gray-400 hover:text-gray-700 hover:bg-gray-100 transition-all"
        >
          <ArrowLeft className="h-5 w-5" />
        </button>
        <div
          className={cn(
            "h-12 w-12 rounded-xl bg-gradient-to-br flex items-center justify-center shadow-md",
            color,
          )}
        >
          <Icon className="h-6 w-6 text-white" />
        </div>
        <div className="flex-1 min-w-0">
          <h2 className="text-xl font-bold text-gray-900">{cat.label}</h2>
          <p className="text-sm text-gray-500">
            {projectName} · {cat.cases.length}/{cat.cases.length} total
            {done > 0 && (
              <>
                {" "}
                ·{" "}
                <span className="text-emerald-600 font-medium">
                  {passed} passed
                </span>
              </>
            )}
          </p>
        </div>
        <button
          onClick={() => setShowAddForm(true)}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-violet-600 text-white text-sm font-semibold shadow-lg shadow-violet-500/20 hover:bg-violet-700 transition-all"
        >
          <Plus className="h-4 w-4" />
          Add Case
        </button>
      </div>

      {/* ── Category Progress ── */}
      <div className="card p-5 mb-6">
        <div className="flex items-center justify-between mb-3">
          <span className="text-sm font-semibold text-gray-700">
            Category Progress
          </span>
          <span
            className={cn(
              "text-sm font-bold",
              progress === 100 ? "text-emerald-600" : "text-violet-600",
            )}
          >
            {progress}%
          </span>
        </div>
        <div className="h-2.5 bg-gray-100 rounded-full overflow-hidden mb-3">
          <div
            className={cn(
              "h-full rounded-full bg-gradient-to-r transition-all duration-700",
              cat.color,
            )}
            style={{ width: `${progress}%` }}
          />
        </div>
        <div className="grid grid-cols-5 gap-2 text-center">
          {[
            { label: "Passed", value: passed, color: "text-emerald-500" },
            { label: "Failed", value: failed, color: "text-red-500" },
            { label: "Blocked", value: blocked, color: "text-amber-500" },
            { label: "Skipped", value: skipped, color: "text-blue-500" },
            { label: "Pending", value: pending, color: "text-gray-400" },
          ].map((s) => (
            <div key={s.label} className="bg-gray-50 rounded-xl py-2 px-1">
              <p className={cn("text-lg font-bold", s.color)}>{s.value}</p>
              <p className="text-[10px] text-gray-400 font-medium">{s.label}</p>
            </div>
          ))}
        </div>
      </div>

      {/* ── Test Cases List ── */}
      <div className="space-y-3">
        {cat.cases.map((tc) => (
          <TestCaseRow
            key={tc.id}
            tc={tc}
            projectId={projectId}
            categoryId={cat.id}
            onUpdate={(tcId, updates) => onUpdate(cat.id, tcId, updates)}
            onDelete={(tcId) => onDeleteCase(cat.id, tcId)}
          />
        ))}

        {/* Add form or button */}
        {showAddForm ? (
          <AddTestCaseForm
            categoryId={cat.id}
            prefix={cat.prefix}
            existingCount={cat.cases.length}
            onAdd={(tc) => {
              onAddCase(cat.id, tc);
              setShowAddForm(false);
            }}
            onClose={() => setShowAddForm(false)}
          />
        ) : (
          <button
            onClick={() => setShowAddForm(true)}
            className="w-full flex items-center justify-center gap-2 py-3 rounded-xl border-2 border-dashed border-violet-200 text-violet-500 text-sm font-semibold hover:border-violet-400 hover:bg-violet-50 transition-all"
          >
            <Plus className="h-4 w-4" />
            Add Test Case
          </button>
        )}
      </div>
    </div>
  );
}

// ── Raw output collapsible ────────────────────────────────────────────

function RawOutputToggle({ answer }: { answer: string }) {
  const [show, setShow] = useState(false);
  return (
    <div className="card !p-0 overflow-hidden">
      <button
        onClick={() => setShow(!show)}
        className="w-full flex items-center justify-between px-5 py-4 hover:bg-gray-50 transition-colors"
      >
        <span className="text-sm font-semibold text-gray-700 flex items-center gap-2">
          <FileText className="h-4 w-4 text-gray-400" />
          Raw Analysis Output
        </span>
        {show ? (
          <ChevronUp className="h-4 w-4 text-gray-400" />
        ) : (
          <ChevronDown className="h-4 w-4 text-gray-400" />
        )}
      </button>
      {show && (
        <div className="border-t border-gray-100 p-5 max-h-96 overflow-y-auto bg-gray-50">
          <pre className="text-xs text-gray-600 whitespace-pre-wrap font-mono leading-relaxed">
            {answer}
          </pre>
        </div>
      )}
    </div>
  );
}

// ── Main inner component ──────────────────────────────────────────────

function QAAiPageInner() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const fileRef = useRef<HTMLInputElement>(null);
  const chatRef = useRef<HTMLDivElement>(null);

  const [connected, setConnected] = useState<boolean | null>(null);
  const retryTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const [projectName, setProjectName] = useState("");
  const [analysisMode, setAnalysisMode] = useState<AnalysisMode>("spec");
  const [platformType, setPlatformType] = useState<PlatformType>("web");
  const [specText, setSpecText] = useState("");
  const [language, setLanguage] = useState<Language>("english");
  const [temperature, setTemperature] = useState(0.7);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [step, setStep] = useState<"input" | "analyzing" | "results">("input");
  const [analyzing, setAnalyzing] = useState(false);
  const [uploadProgress, setUploadProgress] = useState("");
  const [storedProject, setStoredProject] = useState<QAAiStoredProject | null>(
    null,
  );
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [projectId, setProjectId] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [showChat, setShowChat] = useState(false);
  const [selectedCategoryId, setSelectedCategoryId] = useState<string | null>(
    null,
  );

  useEffect(() => {
    const viewId = searchParams.get("view");
    if (viewId) {
      const saved = getQAAiProject(viewId);
      if (saved) {
        setStoredProject(saved);
        setSessionId(saved.session_id);
        setProjectId(saved.id);
        setProjectName(saved.name);
        setStep("results");
      }
    }
    // Immediately check, then poll every 3 s until connected
    checkConnection();
    retryTimerRef.current = setInterval(checkConnection, 3000);
    return () => {
      if (retryTimerRef.current) clearInterval(retryTimerRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (chatRef.current)
      chatRef.current.scrollTop = chatRef.current.scrollHeight;
  }, [chatMessages]);

  async function checkConnection() {
    try {
      await qaAiHealth();
      setConnected(true);
      // Stop polling once connected
      if (retryTimerRef.current) {
        clearInterval(retryTimerRef.current);
        retryTimerRef.current = null;
      }
    } catch {
      setConnected(false);
    }
  }

  // ── Project stats derived from live storedProject state ──────────

  const liveStats = useCallback(() => {
    if (!storedProject)
      return {
        passed: 0,
        failed: 0,
        blocked: 0,
        skipped: 0,
        pending: 0,
        total: 0,
        progress: 0,
      };
    let passed = 0,
      failed = 0,
      blocked = 0,
      skipped = 0,
      pending = 0;
    for (const cat of storedProject.categories) {
      for (const tc of cat.cases) {
        if (tc.status === "passed") passed++;
        else if (tc.status === "failed") failed++;
        else if (tc.status === "blocked") blocked++;
        else if (tc.status === "skipped") skipped++;
        else pending++;
      }
    }
    const total = passed + failed + blocked + skipped + pending;
    const done = passed + failed + blocked + skipped;
    const progress = total > 0 ? Math.round((done / total) * 100) : 0;
    return { passed, failed, blocked, skipped, pending, total, progress };
  }, [storedProject]);

  // ── Handlers for test runner ─────────────────────────────────────

  function handleUpdateTestCase(
    categoryId: string,
    tcId: string,
    updates: Partial<Pick<QAAiTestCase, "status" | "actualResult" | "notes">>,
  ) {
    if (!storedProject) return;
    const updated = updateQAAiTestCase(
      storedProject.id,
      categoryId,
      tcId,
      updates,
    );
    if (updated) {
      // Deep clone to force re-render
      setStoredProject({
        ...updated,
        categories: updated.categories.map((c) => ({
          ...c,
          cases: [...c.cases],
        })),
      });
    }
  }

  function handleAddTestCase(categoryId: string, tc: QAAiTestCase) {
    if (!storedProject) return;
    const updated = addQAAiTestCase(storedProject.id, categoryId, tc);
    if (updated) {
      setStoredProject({
        ...updated,
        categories: updated.categories.map((c) => ({
          ...c,
          cases: [...c.cases],
        })),
      });
    }
  }

  function handleDeleteTestCase(categoryId: string, tcId: string) {
    if (!storedProject) return;
    // Mutate in place (storage layer) by filtering
    const clone: QAAiStoredProject = JSON.parse(JSON.stringify(storedProject));
    const cat = clone.categories.find((c) => c.id === categoryId);
    if (!cat) return;
    cat.cases = cat.cases.filter((c) => c.id !== tcId);
    cat.count = cat.cases.length;
    clone.stats.test_cases = clone.categories.reduce((s, c) => s + c.count, 0);
    saveQAAiProject(clone);
    setStoredProject(clone);
  }

  const modes: {
    id: AnalysisMode;
    label: string;
    icon: React.ComponentType<{ className?: string }>;
    desc: string;
    prompt: string;
  }[] = [
    {
      id: "spec",
      label: "Spec Analysis",
      icon: FileText,
      desc: "Generate test cases from requirements/specs",
      prompt:
        "Analyze this specification and generate comprehensive test cases organized by category:\n\n",
    },
    {
      id: "bug",
      label: "Bug Analysis",
      icon: Bug,
      desc: "Analyze a bug and suggest test coverage",
      prompt:
        "Analyze this bug report and generate test cases to prevent regression:\n\n",
    },
    {
      id: "security",
      label: "Security Audit",
      icon: Shield,
      desc: "Security-focused test case generation",
      prompt:
        "Perform a security audit and generate security-focused test cases for:\n\n",
    },
    {
      id: "api",
      label: "API Testing",
      icon: Zap,
      desc: "API endpoint test case generation",
      prompt:
        "Generate comprehensive API test cases including edge cases, error handling, and security for:\n\n",
    },
    {
      id: "custom",
      label: "Custom Query",
      icon: MessageSquare,
      desc: "Ask anything QA-related",
      prompt: "",
    },
  ];
  const activeMode = modes.find((m) => m.id === analysisMode)!;

  function handleFileSelect(e: React.ChangeEvent<HTMLInputElement>) {
    const validExts = [
      ".md",
      ".txt",
      ".pdf",
      ".docx",
      ".doc",
      ".json",
      ".yaml",
      ".yml",
      ".rst",
    ];
    const valid = Array.from(e.target.files || []).filter((f) =>
      validExts.some((x) => f.name.toLowerCase().endsWith(x)),
    );
    setSelectedFiles((prev) => [...prev, ...valid]);
    if (e.target) e.target.value = "";
  }

  async function handleAnalyze() {
    if (!specText.trim() && selectedFiles.length === 0) return;
    setAnalyzing(true);
    setStep("analyzing");
    try {
      const pid = projectName.trim()
        ? projectName
            .trim()
            .toLowerCase()
            .replace(/\s+/g, "-")
            .replace(/[^a-z0-9-]/g, "")
        : `qa-${Date.now()}`;
      setProjectId(pid);

      if (selectedFiles.length > 0) {
        for (let i = 0; i < selectedFiles.length; i++) {
          setUploadProgress(
            `Uploading ${selectedFiles[i].name} (${i + 1}/${selectedFiles.length})...`,
          );
          try {
            await qaAiUploadFile(pid, selectedFiles[i]);
          } catch {}
        }
      }
      if (specText.trim() && selectedFiles.length > 0) {
        setUploadProgress("Indexing specification text...");
        try {
          await qaAiUploadText(pid, "spec_input", specText);
        } catch {}
      }

      setUploadProgress("🔍 Analyzing with QA-Sentinel AI...");
      const result: QAAiAnalyzeResponse = await qaAiAnalyze({
        question: activeMode.prompt + specText,
        project_id: selectedFiles.length > 0 ? pid : undefined,
        language,
        temperature,
        max_tokens: 4096,
        platform_type: platformType,
      });

      const { categories, gaps } = parseQAAiResponse(result.answer);
      const displayName =
        projectName.trim() || `QA AI — ${new Date().toLocaleDateString()}`;
      const uid = `qai-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;

      const stored: QAAiStoredProject = {
        id: uid,
        name: displayName,
        mode: analysisMode,
        created_at: new Date().toISOString(),
        session_id: result.session_id,
        categories,
        gaps,
        stats: {
          test_cases:
            result.stats.test_cases ??
            categories.reduce((s, c) => s + c.count, 0),
          gaps: result.stats.gaps ?? gaps.length,
          word_count: result.stats.word_count ?? 0,
          categories: categories.length,
        },
        rawAnswer: result.answer,
      };

      saveQAAiProject(stored);
      setStoredProject(stored);
      setSessionId(result.session_id);
      setStep("results");
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data
          ?.detail ||
        (err as Error)?.message ||
        "Analysis failed. Make sure QA-Sentinel server is running on port 8001.";
      alert(msg);
      setStep("input");
    } finally {
      setAnalyzing(false);
      setUploadProgress("");
    }
  }

  async function handleChatSend() {
    if (!chatInput.trim() || chatLoading) return;
    const msg = chatInput;
    setChatMessages((p) => [
      ...p,
      { role: "user", content: msg, timestamp: new Date() },
    ]);
    setChatInput("");
    setChatLoading(true);
    try {
      const res: QAAiChatResponse = await qaAiChat({
        message: msg,
        session_id: sessionId || undefined,
        project_id: projectId || undefined,
      });
      setSessionId(res.session_id);
      setChatMessages((p) => [
        ...p,
        { role: "assistant", content: res.reply, timestamp: new Date() },
      ]);
    } catch {
      setChatMessages((p) => [
        ...p,
        {
          role: "assistant",
          content: "⚠️ Sorry, I couldn't process that. Please try again.",
          timestamp: new Date(),
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  }

  function handleReset() {
    setStep("input");
    setStoredProject(null);
    setSessionId(null);
    setProjectId(null);
    setChatMessages([]);
    setShowChat(false);
    setSpecText("");
    setSelectedFiles([]);
    setProjectName("");
    setUploadProgress("");
    router.replace("/qa-ai");
  }

  function handleCopy() {
    if (storedProject) {
      navigator.clipboard.writeText(storedProject.rawAnswer);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  }

  const stats = liveStats();
  const allDone = storedProject && stats.pending === 0 && stats.total > 0;

  // ── Render ───────────────────────────────────────────────────────────

  return (
    <div className="min-h-screen p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-8 animate-fade-in">
        <div className="flex items-center gap-4">
          <button
            onClick={() => router.push("/qa")}
            className="p-2 rounded-xl text-gray-400 hover:text-gray-600 hover:bg-gray-100 transition-all"
          >
            <ArrowLeft className="h-5 w-5" />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
              <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 flex items-center justify-center shadow-lg shadow-violet-500/30">
                <Brain className="h-5 w-5 text-white" />
              </div>
              QA-Sentinel AI
            </h1>
            <p className="text-gray-500 mt-1">
              AI-powered test case generation, gap analysis &amp; interactive
              test runner
            </p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          {connected === null ? (
            <span className="flex items-center gap-2 text-sm text-gray-400">
              <Loader2 className="h-4 w-4 animate-spin" />
              Checking...
            </span>
          ) : connected ? (
            <span className="flex items-center gap-2 text-sm text-emerald-600 bg-emerald-50 px-3 py-1.5 rounded-full border border-emerald-200">
              <CheckCircle2 className="h-4 w-4" />
              QA-Sentinel Connected
            </span>
          ) : (
            <button
              onClick={() => {
                checkConnection();
                if (!retryTimerRef.current) {
                  retryTimerRef.current = setInterval(checkConnection, 3000);
                }
              }}
              className="flex items-center gap-2 text-sm text-amber-600 bg-amber-50 px-3 py-1.5 rounded-full hover:bg-amber-100 transition-all border border-amber-200"
            >
              <AlertTriangle className="h-4 w-4" />
              Not Connected — Retry
            </button>
          )}
        </div>
      </div>

      {/* ══ INPUT ══════════════════════════════════════════════════════ */}
      {step === "input" && (
        <div className="max-w-4xl mx-auto space-y-6 animate-fade-in-up">
          {/* Project Name */}
          <div className="card">
            <label className="label">
              Project Name{" "}
              <span className="text-gray-400 font-normal">(Optional)</span>
            </label>
            <input
              type="text"
              value={projectName}
              onChange={(e) => setProjectName(e.target.value)}
              placeholder="e.g., E-Commerce Checkout, User Auth Module"
              className="input"
            />
            <p className="text-xs text-gray-400 mt-1.5">
              Saved under this name — will appear in the QA Reports list.
            </p>
          </div>

          {/* Analysis Mode */}
          <div className="card">
            <label className="label mb-3">Analysis Type</label>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
              {modes.map((m) => {
                const Icon = m.icon;
                return (
                  <button
                    key={m.id}
                    onClick={() => setAnalysisMode(m.id)}
                    className={cn(
                      "flex flex-col items-center gap-2 p-4 rounded-xl border-2 transition-all duration-200",
                      analysisMode === m.id
                        ? "border-violet-500 bg-violet-50 text-violet-700 shadow-md shadow-violet-500/10"
                        : "border-gray-200 bg-white text-gray-500 hover:border-gray-300 hover:bg-gray-50",
                    )}
                  >
                    <Icon className="h-5 w-5" />
                    <span className="text-xs font-semibold">{m.label}</span>
                  </button>
                );
              })}
            </div>
            <p className="text-xs text-gray-400 mt-2">{activeMode.desc}</p>
          </div>

          {/* Platform Type */}
          <div className="card">
            <label className="label mb-3">Platform Type</label>
            <p className="text-xs text-gray-400 mb-3">
              Select your application platform — test cases will be tailored specifically for it.
            </p>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {([
                { id: "web" as PlatformType, label: "Website", icon: Globe, desc: "Web app / SPA / PWA", color: "border-blue-500 bg-blue-50 text-blue-700" },
                { id: "mobile_android" as PlatformType, label: "Android App", icon: Smartphone, desc: "Native Android", color: "border-green-500 bg-green-50 text-green-700" },
                { id: "mobile_ios" as PlatformType, label: "iOS App", icon: Smartphone, desc: "Native iOS / Swift", color: "border-gray-500 bg-gray-50 text-gray-700" },
                { id: "mobile_both" as PlatformType, label: "Mobile (Both)", icon: Smartphone, desc: "Android + iOS", color: "border-violet-500 bg-violet-50 text-violet-700" },
                { id: "desktop" as PlatformType, label: "Desktop App", icon: BarChart3, desc: "Windows / Mac / Linux", color: "border-indigo-500 bg-indigo-50 text-indigo-700" },
                { id: "cross_platform" as PlatformType, label: "Cross Platform", icon: RefreshCw, desc: "Web + Mobile + Desktop", color: "border-amber-500 bg-amber-50 text-amber-700" },
                { id: "api_only" as PlatformType, label: "API / Backend", icon: Zap, desc: "REST / GraphQL service", color: "border-purple-500 bg-purple-50 text-purple-700" },
              ]).map((p) => {
                const PIcon = p.icon;
                const isActive = platformType === p.id;
                return (
                  <button
                    key={p.id}
                    onClick={() => setPlatformType(p.id)}
                    className={cn(
                      "flex flex-col items-center gap-1.5 p-4 rounded-xl border-2 transition-all duration-200",
                      isActive
                        ? `${p.color} shadow-md`
                        : "border-gray-200 bg-white text-gray-500 hover:border-gray-300 hover:bg-gray-50",
                    )}
                  >
                    <PIcon className="h-5 w-5" />
                    <span className="text-xs font-bold">{p.label}</span>
                    <span className={cn("text-[10px]", isActive ? "opacity-80" : "text-gray-400")}>{p.desc}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Input Area */}
          <div className="card">
            <label className="label">
              {analysisMode === "bug"
                ? "Bug Report / Description"
                : analysisMode === "api"
                  ? "API Endpoints / Specification"
                  : analysisMode === "security"
                    ? "Feature / System to Audit"
                    : analysisMode === "custom"
                      ? "Your Question"
                      : "Requirements / Specification"}
            </label>
            <textarea
              value={specText}
              onChange={(e) => setSpecText(e.target.value)}
              rows={8}
              className="input font-mono text-sm !rounded-xl resize-y min-h-[160px]"
              placeholder={
                analysisMode === "bug"
                  ? "Describe the bug:\n\nSteps to reproduce:\n1. Login as user\n2. Click logout\n3. Press browser back\n4. Dashboard is still visible\n\nExpected: Redirect to login\nActual: Shows cached dashboard"
                  : analysisMode === "api"
                    ? "Describe your API:\n\nGET /api/users - returns user list\nPOST /api/users - creates user\nDELETE /api/users/:id - deletes user\n\nAuthentication: Bearer JWT"
                    : analysisMode === "security"
                      ? "Describe the feature to audit:\n\nUser authentication with:\n- Email + password login\n- OAuth (Google, GitHub)\n- Password reset via email\n- Session management with JWT"
                      : analysisMode === "custom"
                        ? "Ask any QA question...\n\nExamples:\n- Test cases for payment processing?\n- How to test file upload restrictions?\n- Best practices for real-time chat testing?"
                        : "Paste your requirements or specs here...\n\nExample:\n## Login Feature\nUsers can login with email and password.\nFailed login shows an error message.\nAfter 5 failed attempts, account is locked for 30 minutes."
              }
            />
          </div>

          {/* File Upload */}
          <div className="card">
            <label className="label">
              Upload Files{" "}
              <span className="text-gray-400 font-normal">(Optional)</span>
            </label>
            <p className="text-xs text-gray-400 mb-3">
              Upload specs, BRDs, or API docs for richer context. Supports: .md,
              .txt, .pdf, .docx, .json, .yaml
            </p>
            <div
              onClick={() => fileRef.current?.click()}
              className="border-2 border-dashed border-gray-200 rounded-xl p-8 text-center cursor-pointer hover:border-violet-400 hover:bg-violet-50/30 transition-all duration-200"
            >
              <FileUp className="h-8 w-8 text-gray-300 mx-auto mb-2" />
              <p className="text-sm text-gray-500">
                Click to browse or drag files here
              </p>
              <p className="text-xs text-gray-400 mt-1">Max 10 MB per file</p>
            </div>
            <input
              ref={fileRef}
              type="file"
              multiple
              accept=".md,.txt,.pdf,.docx,.doc,.json,.yaml,.yml,.rst"
              onChange={handleFileSelect}
              className="hidden"
            />
            {selectedFiles.length > 0 && (
              <div className="mt-3 space-y-2">
                {selectedFiles.map((f, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2"
                  >
                    <div className="flex items-center gap-2 text-sm text-gray-600">
                      <FileText className="h-4 w-4 text-violet-400" />
                      <span>{f.name}</span>
                      <span className="text-xs text-gray-400">
                        ({(f.size / 1024).toFixed(1)} KB)
                      </span>
                    </div>
                    <button
                      onClick={() =>
                        setSelectedFiles((p) => p.filter((_, j) => j !== i))
                      }
                      className="p-1 text-gray-400 hover:text-red-500 transition-all"
                    >
                      <X className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Advanced */}
          <div className="card">
            <button
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="flex items-center gap-2 text-sm font-semibold text-gray-600 hover:text-gray-900 transition-all"
            >
              {showAdvanced ? (
                <ChevronUp className="h-4 w-4" />
              ) : (
                <ChevronDown className="h-4 w-4" />
              )}
              Advanced Options
            </button>
            {showAdvanced && (
              <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="label flex items-center gap-2">
                    <Globe className="h-4 w-4 text-violet-400" />
                    Response Language
                  </label>
                  <select
                    value={language}
                    onChange={(e) => setLanguage(e.target.value as Language)}
                    className="input"
                  >
                    <option value="english">English</option>
                    <option value="hindi">Hindi (हिंदी)</option>
                    <option value="gujarati">Gujarati (ગુજરાતી)</option>
                  </select>
                </div>
                <div>
                  <label className="label flex items-center gap-2">
                    <Thermometer className="h-4 w-4 text-violet-400" />
                    Creativity: {temperature.toFixed(1)}
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.1"
                    value={temperature}
                    onChange={(e) => setTemperature(parseFloat(e.target.value))}
                    className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-violet-500"
                  />
                  <div className="flex justify-between text-xs text-gray-400 mt-1">
                    <span>Precise</span>
                    <span>Creative</span>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Submit */}
          <button
            onClick={handleAnalyze}
            disabled={
              (!specText.trim() && selectedFiles.length === 0) ||
              analyzing ||
              !connected
            }
            className={cn(
              "w-full flex items-center justify-center gap-3 rounded-xl px-6 py-4 text-base font-bold shadow-lg transition-all duration-300 hover:-translate-y-0.5",
              connected
                ? "bg-gradient-to-r from-violet-600 to-purple-600 text-white shadow-violet-500/25 hover:shadow-xl hover:shadow-violet-500/30"
                : "bg-gray-200 text-gray-400 cursor-not-allowed shadow-none",
              "disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none",
            )}
          >
            <Sparkles className="h-5 w-5" />
            {!connected
              ? "QA-Sentinel Not Connected"
              : !specText.trim() && selectedFiles.length === 0
                ? "Enter specs or upload files to analyze"
                : "Analyze with QA-Sentinel AI"}
          </button>
        </div>
      )}

      {/* ══ ANALYZING ══════════════════════════════════════════════════ */}
      {step === "analyzing" && (
        <div className="max-w-2xl mx-auto text-center py-20 animate-fade-in">
          <div className="h-20 w-20 mx-auto rounded-2xl bg-gradient-to-br from-violet-500/20 to-purple-500/20 flex items-center justify-center mb-6">
            <Brain className="h-10 w-10 text-violet-500 animate-pulse" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-3">
            QA-Sentinel is Analyzing...
          </h2>
          <p className="text-gray-500 mb-4">
            {uploadProgress ||
              "Generating comprehensive test cases, finding gaps, and building recommendations..."}
          </p>
          <div className="flex items-center justify-center gap-2">
            <Loader2 className="h-5 w-5 animate-spin text-violet-500" />
            <span className="text-sm text-violet-600 font-medium">
              This may take 30–60 seconds
            </span>
          </div>
        </div>
      )}

      {/* ══ RESULTS ════════════════════════════════════════════════════ */}
      {step === "results" && storedProject && (
        <div className="max-w-6xl mx-auto animate-fade-in-up">
          {/* All done celebration */}
          {allDone && (
            <div className="card p-5 mb-6 border-emerald-500/30 bg-emerald-500/5 animate-fade-in-up">
              <div className="flex items-center gap-4">
                <div className="h-11 w-11 rounded-xl bg-emerald-500/20 flex items-center justify-center shrink-0">
                  <PartyPopper className="h-6 w-6 text-emerald-500" />
                </div>
                <div>
                  <h3 className="text-base font-bold text-emerald-700">
                    All Test Cases Executed!
                  </h3>
                  <p className="text-sm text-emerald-600">
                    {stats.passed} passed · {stats.failed} failed ·{" "}
                    {stats.blocked} blocked · {stats.skipped} skipped
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Results Header */}
          <div className="flex items-start justify-between mb-6 gap-4 flex-wrap">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
                <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 flex items-center justify-center shadow-md">
                  <Brain className="h-4 w-4 text-white" />
                </div>
                {storedProject.name}
              </h2>
              <div className="flex items-center gap-3 mt-2 text-sm text-gray-500 flex-wrap">
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-violet-100 text-violet-700 text-xs font-bold border border-violet-200">
                  <Brain className="h-3 w-3" />
                  QA AI
                </span>
                <span>
                  {new Date(storedProject.created_at).toLocaleDateString()}
                </span>
                <span>·</span>
                <span className="capitalize">{storedProject.mode} mode</span>
              </div>
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <button
                onClick={handleCopy}
                className="flex items-center gap-2 px-4 py-2 rounded-xl bg-white border border-gray-200 text-sm font-medium text-gray-600 hover:bg-gray-50 transition-all"
              >
                {copied ? (
                  <Check className="h-4 w-4 text-emerald-500" />
                ) : (
                  <Copy className="h-4 w-4" />
                )}
                {copied ? "Copied!" : "Copy Raw"}
              </button>
              <button
                onClick={() => setShowChat(!showChat)}
                className={cn(
                  "flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all",
                  showChat
                    ? "bg-violet-100 text-violet-700 border border-violet-200"
                    : "bg-gradient-to-r from-violet-600 to-purple-600 text-white shadow-lg shadow-violet-500/20",
                )}
              >
                <MessageSquare className="h-4 w-4" />
                {showChat ? "Hide Chat" : "Follow-up Chat"}
              </button>
              <button
                onClick={handleReset}
                className="flex items-center gap-2 px-4 py-2 rounded-xl bg-white border border-gray-200 text-sm font-medium text-gray-600 hover:bg-gray-50 transition-all"
              >
                <RotateCcw className="h-4 w-4" />
                New Analysis
              </button>
            </div>
          </div>

          {/* 6-stat row (like QA Analysis) */}
          <div className="grid grid-cols-3 md:grid-cols-6 gap-3 mb-5 animate-fade-in-up">
            {[
              {
                label: "Total",
                value: stats.total,
                color: "text-gray-900",
                bg: "bg-gray-100",
              },
              {
                label: "Passed",
                value: stats.passed,
                color: "text-emerald-500",
                bg: "bg-emerald-500/15",
              },
              {
                label: "Failed",
                value: stats.failed,
                color: "text-red-500",
                bg: "bg-red-500/15",
              },
              {
                label: "Blocked",
                value: stats.blocked,
                color: "text-amber-500",
                bg: "bg-amber-500/15",
              },
              {
                label: "Skipped",
                value: stats.skipped,
                color: "text-blue-500",
                bg: "bg-blue-500/15",
              },
              {
                label: "Pending",
                value: stats.pending,
                color: "text-gray-400",
                bg: "bg-gray-100",
              },
            ].map((s) => (
              <div key={s.label} className="card p-4 text-center">
                <p className={cn("text-2xl font-bold", s.color)}>{s.value}</p>
                <p className="text-xs text-gray-500">{s.label}</p>
              </div>
            ))}
          </div>

          {/* Overall Progress bar */}
          <div
            className="card p-5 mb-5 animate-fade-in-up"
            style={{ animationDelay: "80ms" }}
          >
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-gray-700">
                Overall Progress
              </h3>
              <span
                className={cn(
                  "text-sm font-bold",
                  stats.progress === 100
                    ? "text-emerald-600"
                    : "text-violet-600",
                )}
              >
                {stats.progress}%
              </span>
            </div>
            <div className="h-3 bg-gray-100 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-violet-500 to-purple-400 rounded-full transition-all duration-700 ease-out"
                style={{ width: `${stats.progress}%` }}
              />
            </div>
            <div className="flex justify-between mt-2 text-xs text-gray-400">
              <span>
                Pass Rate:{" "}
                {stats.total > 0
                  ? ((stats.passed / stats.total) * 100).toFixed(1)
                  : "0.0"}
                %
              </span>
              <span>
                {stats.pending > 0
                  ? `~${stats.pending} test cases remaining`
                  : "All tests executed"}
              </span>
            </div>
          </div>

          <div
            className={cn(
              "grid gap-6",
              showChat ? "grid-cols-1 lg:grid-cols-5" : "grid-cols-1",
            )}
          >
            {/* Main */}
            <div className={cn(showChat ? "lg:col-span-3" : "")}>
              {/* Category detail view — shown when a category is selected */}
              {selectedCategoryId &&
              storedProject.categories.find(
                (c) => c.id === selectedCategoryId,
              ) ? (
                <CategoryDetailView
                  cat={
                    storedProject.categories.find(
                      (c) => c.id === selectedCategoryId,
                    )!
                  }
                  projectId={storedProject.id}
                  projectName={storedProject.name}
                  onBack={() => setSelectedCategoryId(null)}
                  onUpdate={handleUpdateTestCase}
                  onAddCase={handleAddTestCase}
                  onDeleteCase={handleDeleteTestCase}
                />
              ) : (
                <>
                  {/* Category Cards — 3-col grid */}
                  {storedProject.categories.length > 0 && (
                    <div className="mb-6">
                      <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                        <FlaskConical className="h-5 w-5 text-violet-500" />
                        Test Categories
                      </h3>
                      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        {storedProject.categories.map((cat, i) => (
                          <CategoryCard
                            key={cat.id}
                            cat={cat}
                            index={i}
                            projectId={storedProject.id}
                            onSelect={setSelectedCategoryId}
                          />
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Gaps */}
                  {storedProject.gaps.length > 0 && (
                    <div className="mb-6">
                      <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center gap-2">
                        <AlertTriangle className="h-5 w-5 text-amber-500" />
                        Requirement Gaps
                        <span className="text-sm font-normal text-gray-400">
                          ({storedProject.gaps.length} found)
                        </span>
                      </h3>
                      <div className="space-y-2">
                        {storedProject.gaps.map((gap) => (
                          <div
                            key={gap.id}
                            className="flex items-start gap-3 bg-amber-50 border border-amber-200 rounded-xl px-4 py-3"
                          >
                            <AlertTriangle className="h-4 w-4 text-amber-500 mt-0.5 shrink-0" />
                            <p className="text-sm text-amber-800">{gap.text}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  <RawOutputToggle answer={storedProject.rawAnswer} />
                </>
              )}
            </div>

            {/* Chat */}
            {showChat && (
              <div className="card !p-0 overflow-hidden lg:col-span-2 flex flex-col h-[78vh]">
                <div className="bg-gradient-to-r from-violet-600 to-indigo-600 px-4 py-3">
                  <h3 className="text-white font-bold text-sm flex items-center gap-2">
                    <MessageSquare className="h-4 w-4" />
                    Follow-up Chat
                  </h3>
                  <p className="text-violet-200 text-xs mt-0.5">
                    Ask follow-up questions about the analysis
                  </p>
                </div>
                <div
                  ref={chatRef}
                  className="flex-1 overflow-y-auto p-4 space-y-4"
                >
                  {chatMessages.length === 0 && (
                    <div className="text-center py-8">
                      <MessageSquare className="h-8 w-8 text-gray-300 mx-auto mb-3" />
                      <p className="text-sm text-gray-400">
                        Ask follow-up questions...
                      </p>
                      <div className="mt-4 space-y-2">
                        {[
                          "Add more edge case tests",
                          "What about performance testing?",
                          "Explain the security test cases",
                        ].map((s) => (
                          <button
                            key={s}
                            onClick={() => {
                              setChatInput(s);
                              setTimeout(handleChatSend, 100);
                            }}
                            className="block w-full text-left text-xs text-violet-600 bg-violet-50 px-3 py-2 rounded-lg hover:bg-violet-100 transition-all"
                          >
                            💡 {s}
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                  {chatMessages.map((msg, i) => (
                    <div
                      key={i}
                      className={cn(
                        "flex",
                        msg.role === "user" ? "justify-end" : "justify-start",
                      )}
                    >
                      <div
                        className={cn(
                          "max-w-[85%] rounded-2xl px-4 py-3 text-sm",
                          msg.role === "user"
                            ? "bg-violet-600 text-white rounded-br-md"
                            : "bg-gray-100 text-gray-800 rounded-bl-md",
                        )}
                      >
                        <div className="whitespace-pre-wrap leading-relaxed">
                          {msg.content}
                        </div>
                        <p
                          className={cn(
                            "text-[10px] mt-1",
                            msg.role === "user"
                              ? "text-violet-200"
                              : "text-gray-400",
                          )}
                        >
                          {msg.timestamp.toLocaleTimeString([], {
                            hour: "2-digit",
                            minute: "2-digit",
                          })}
                        </p>
                      </div>
                    </div>
                  ))}
                  {chatLoading && (
                    <div className="flex justify-start">
                      <div className="bg-gray-100 rounded-2xl rounded-bl-md px-4 py-3 flex items-center gap-2">
                        <Loader2 className="h-4 w-4 animate-spin text-violet-500" />
                        <span className="text-sm text-gray-500">
                          Thinking...
                        </span>
                      </div>
                    </div>
                  )}
                </div>
                <div className="border-t border-gray-100 p-3">
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={chatInput}
                      onChange={(e) => setChatInput(e.target.value)}
                      onKeyDown={(e) =>
                        e.key === "Enter" && !e.shiftKey && handleChatSend()
                      }
                      placeholder="Ask a follow-up question..."
                      className="input !py-2.5 !text-sm flex-1"
                    />
                    <button
                      onClick={handleChatSend}
                      disabled={!chatInput.trim() || chatLoading}
                      className="flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-r from-violet-600 to-purple-600 text-white shadow-lg shadow-violet-500/20 disabled:opacity-50 transition-all hover:shadow-xl"
                    >
                      <Send className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

// ── Default export with Suspense (required for useSearchParams) ───────

export default function QAAiPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen flex items-center justify-center">
          <Loader2 className="h-8 w-8 text-violet-500 animate-spin" />
        </div>
      }
    >
      <QAAiPageInner />
    </Suspense>
  );
}
