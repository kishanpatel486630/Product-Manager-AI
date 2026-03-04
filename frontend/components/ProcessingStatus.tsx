"use client";

import { useEffect, useState } from "react";
import {
  CheckCircle2,
  Loader2,
  Clock,
  XCircle,
  Brain,
  FileText,
  KanbanSquare,
  Search,
  Map,
  Layout,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import type { AgentProgress, AgentStatus } from "@/lib/types";
import { getAgentProgress } from "@/lib/api";

interface ProcessingStatusProps {
  meetingId: string;
  onComplete?: () => void;
}

const agentConfig = [
  {
    key: "orchestrator",
    label: "Meeting Analyzer",
    icon: Brain,
    gradient: "from-violet-500 to-purple-500",
  },
  {
    key: "requirements",
    label: "BRD/FRD Generator",
    icon: FileText,
    gradient: "from-blue-500 to-indigo-500",
  },
  {
    key: "agile",
    label: "Sprint Planner",
    icon: KanbanSquare,
    gradient: "from-emerald-500 to-teal-500",
  },
  {
    key: "competitors",
    label: "Competitor Analyst",
    icon: Search,
    gradient: "from-purple-500 to-pink-500",
  },
  {
    key: "roadmap",
    label: "Roadmap Planner",
    icon: Map,
    gradient: "from-orange-500 to-amber-500",
  },
  {
    key: "wireframes",
    label: "UI/UX Designer",
    icon: Layout,
    gradient: "from-pink-500 to-rose-500",
  },
  {
    key: "qa",
    label: "QA Validator",
    icon: ShieldCheck,
    gradient: "from-teal-500 to-cyan-500",
  },
] as const;

function StatusIcon({ status }: { status: AgentStatus }) {
  switch (status) {
    case "completed":
      return <CheckCircle2 className="h-5 w-5 text-emerald-500" />;
    case "running":
      return <Loader2 className="h-5 w-5 text-primary-500 animate-spin" />;
    case "failed":
      return <XCircle className="h-5 w-5 text-red-500" />;
    default:
      return <Clock className="h-5 w-5 text-gray-300" />;
  }
}

function StatusLabel({ status }: { status: AgentStatus }) {
  const styles: Record<string, string> = {
    completed: "bg-emerald-100 text-emerald-700",
    running: "bg-primary-100 text-primary-700 animate-pulse-soft",
    failed: "bg-red-100 text-red-700",
    pending: "bg-gray-100 text-gray-500",
  };
  return (
    <span
      className={`text-[11px] font-semibold px-2 py-0.5 rounded-full capitalize ${styles[status] || styles.pending}`}
    >
      {status}
    </span>
  );
}

export default function ProcessingStatus({
  meetingId,
  onComplete,
}: ProcessingStatusProps) {
  const [progress, setProgress] = useState<AgentProgress | null>(null);

  useEffect(() => {
    let interval: NodeJS.Timeout;

    const fetchProgress = async () => {
      try {
        const data = await getAgentProgress(meetingId);
        setProgress(data);

        if (data.overall_progress >= 100) {
          clearInterval(interval);
          onComplete?.();
        }
      } catch (err) {
        console.error("Failed to fetch progress:", err);
      }
    };

    fetchProgress();
    interval = setInterval(fetchProgress, 3000);

    return () => clearInterval(interval);
  }, [meetingId, onComplete]);

  if (!progress) {
    return (
      <div className="card">
        <div className="flex flex-col items-center justify-center py-10">
          <div className="relative">
            <Loader2 className="h-8 w-8 animate-spin text-primary-500" />
            <Sparkles className="absolute -top-1 -right-1 h-3 w-3 text-amber-400 animate-pulse-soft" />
          </div>
          <span className="mt-3 text-gray-500 font-medium text-sm">
            Connecting to AI agents...
          </span>
        </div>
      </div>
    );
  }

  const completedCount = agentConfig.filter(
    ({ key }) =>
      (progress[key as keyof AgentProgress] as AgentStatus) === "completed",
  ).length;

  return (
    <div className="card overflow-hidden relative">
      {/* Animated gradient top bar */}
      <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-primary-500 via-purple-500 to-pink-500 animate-gradient-x" />

      <div className="flex items-center justify-between mb-5 pt-2">
        <div className="flex items-center gap-2.5">
          <div className="relative">
            <Sparkles className="h-5 w-5 text-primary-500 animate-pulse-soft" />
          </div>
          <h3 className="text-lg font-bold text-gray-900">AI Agents Working</h3>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-xs text-gray-500 font-medium">
            {completedCount}/{agentConfig.length} agents
          </span>
          <span className="text-sm font-bold bg-gradient-to-r from-primary-600 to-purple-600 bg-clip-text text-transparent">
            {progress.overall_progress}%
          </span>
        </div>
      </div>

      {/* Overall progress bar */}
      <div className="w-full bg-gray-100 rounded-full h-2.5 mb-6 overflow-hidden">
        <div
          className="h-full rounded-full bg-gradient-to-r from-primary-500 via-purple-500 to-pink-500 transition-all duration-700 ease-out relative"
          style={{ width: `${progress.overall_progress}%` }}
        >
          <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/30 to-transparent animate-shimmer" />
        </div>
      </div>

      {/* Individual agents */}
      <div className="space-y-2">
        {agentConfig.map(({ key, label, icon: Icon, gradient }, i) => {
          const status = progress[key as keyof AgentProgress] as AgentStatus;
          const isRunning = status === "running";
          const isCompleted = status === "completed";
          return (
            <div
              key={key}
              className={`flex items-center gap-3 rounded-xl border px-4 py-3 transition-all duration-300 ${
                isRunning
                  ? "border-primary-200 bg-gradient-to-r from-primary-50/50 to-purple-50/50 shadow-sm"
                  : isCompleted
                    ? "border-emerald-100 bg-emerald-50/30"
                    : "border-gray-100 bg-white"
              }`}
              style={{ animationDelay: `${i * 60}ms` }}
            >
              <div
                className={`rounded-lg p-1.5 ${
                  isRunning
                    ? `bg-gradient-to-br ${gradient} text-white shadow-sm`
                    : isCompleted
                      ? "bg-emerald-100 text-emerald-600"
                      : "bg-gray-100 text-gray-400"
                } transition-all duration-300`}
              >
                <Icon className="h-4 w-4" />
              </div>
              <span
                className={`flex-1 text-sm font-medium transition-colors ${
                  isRunning
                    ? "text-gray-900"
                    : isCompleted
                      ? "text-emerald-700"
                      : "text-gray-500"
                }`}
              >
                {label}
              </span>
              <StatusLabel status={status} />
              <StatusIcon status={status} />
            </div>
          );
        })}
      </div>
    </div>
  );
}
