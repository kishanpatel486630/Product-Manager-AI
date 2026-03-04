"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  PlusCircle,
  Sparkles,
  FileText,
  CheckCircle2,
  AlertCircle,
  TrendingUp,
  Clock,
  Zap,
  ArrowRight,
  Brain,
  Activity,
} from "lucide-react";
import MeetingCard from "@/components/MeetingCard";
import EditModal from "@/components/EditModal";
import ConfirmModal from "@/components/ConfirmModal";
import {
  getMeetingHistory,
  getConfigStatus,
  updateMeeting,
  deleteMeeting,
} from "@/lib/api";
import type { ConfigStatus } from "@/lib/api";
import type { Meeting, MeetingUpdate } from "@/lib/types";

function AnimatedCounter({
  target,
  duration = 1000,
}: {
  target: number;
  duration?: number;
}) {
  const [count, setCount] = useState(0);
  useEffect(() => {
    if (target === 0) return;
    let start = 0;
    const step = Math.ceil(target / (duration / 30));
    const timer = setInterval(() => {
      start += step;
      if (start >= target) {
        setCount(target);
        clearInterval(timer);
      } else {
        setCount(start);
      }
    }, 30);
    return () => clearInterval(timer);
  }, [target, duration]);
  return <>{count}</>;
}

export default function DashboardHome() {
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [config, setConfig] = useState<ConfigStatus | null>(null);
  const [editTarget, setEditTarget] = useState<Meeting | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Meeting | null>(null);

  useEffect(() => {
    getConfigStatus()
      .then(setConfig)
      .catch(() => null);
    const fetchMeetings = async () => {
      try {
        const data = await getMeetingHistory();
        setMeetings(data.meetings);
      } catch {
        setError(
          "Unable to connect to backend. Make sure the API server is running on port 8000.",
        );
      } finally {
        setLoading(false);
      }
    };
    fetchMeetings();
  }, []);

  const stats = {
    total: meetings.length,
    completed: meetings.filter((m) => m.status === "completed").length,
    processing: meetings.filter((m) =>
      ["processing", "in_progress", "bot_joining", "transcribing"].includes(
        m.status,
      ),
    ).length,
    failed: meetings.filter((m) => m.status === "failed").length,
  };

  async function handleSaveEdit(values: Record<string, string>) {
    if (!editTarget) return;
    const data: MeetingUpdate = {
      client_name: values.client_name || undefined,
      project_name: values.project_name || undefined,
    };
    const updated = await updateMeeting(editTarget.id, data);
    setMeetings((prev) => prev.map((m) => (m.id === updated.id ? updated : m)));
  }

  async function handleConfirmDelete() {
    if (!deleteTarget) return;
    await deleteMeeting(deleteTarget.id);
    setMeetings((prev) => prev.filter((m) => m.id !== deleteTarget.id));
  }

  return (
    <div className="max-w-6xl mx-auto">
      {/* Hero Header */}
      <div className="relative rounded-3xl gradient-mesh p-8 mb-8 border border-primary-100/50 overflow-hidden animate-fade-in">
        {/* Decorative orbs */}
        <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-to-bl from-primary-400/10 to-transparent rounded-full blur-3xl" />
        <div className="absolute bottom-0 left-20 w-48 h-48 bg-gradient-to-tr from-purple-400/10 to-transparent rounded-full blur-2xl" />

        <div className="relative flex items-start justify-between">
          <div>
            <div className="flex items-center gap-3 mb-3">
              <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-primary-500 to-purple-600 flex items-center justify-center shadow-lg shadow-primary-500/30 animate-float">
                <Brain className="h-5 w-5 text-white" />
              </div>
              {config?.demo_mode && (
                <span className="demo-badge">
                  <Zap className="h-3 w-3" />
                  Demo Mode
                </span>
              )}
            </div>
            <h1 className="text-3xl font-extrabold text-gray-900 mb-2">
              Welcome to <span className="gradient-text">AI Scribe</span>
            </h1>
            <p className="text-gray-500 max-w-md text-base">
              Transform meeting transcripts into complete project documentation
              with AI-powered analysis agents.
            </p>
          </div>
          <Link
            href="/meetings/new"
            className="btn-primary gap-2 text-base py-3 px-6 animate-fade-in-up"
            style={{ animationDelay: "200ms" }}
          >
            <PlusCircle className="h-5 w-5" />
            New Analysis
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        {config?.demo_mode && (
          <div
            className="relative mt-5 flex items-center gap-2 bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-200/60 rounded-xl px-4 py-2.5 text-sm animate-fade-in-up"
            style={{ animationDelay: "300ms" }}
          >
            <Sparkles className="h-4 w-4 text-amber-500" />
            <span className="text-amber-700">
              <strong>Demo Mode Active</strong> — No API keys needed. AI outputs
              are simulated with realistic data.
              <span className="text-amber-500 ml-1">
                Add your OpenAI key to backend/.env for real AI processing.
              </span>
            </span>
          </div>
        )}
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8 stagger-children">
        {[
          {
            icon: Activity,
            label: "Total Meetings",
            value: stats.total,
            gradient: "from-primary-500 to-primary-600",
            iconBg: "bg-primary-50",
            iconColor: "text-primary-600",
            shadow: "shadow-primary-500/10",
          },
          {
            icon: CheckCircle2,
            label: "Completed",
            value: stats.completed,
            gradient: "from-emerald-500 to-emerald-600",
            iconBg: "bg-emerald-50",
            iconColor: "text-emerald-600",
            shadow: "shadow-emerald-500/10",
          },
          {
            icon: Clock,
            label: "Processing",
            value: stats.processing,
            gradient: "from-blue-500 to-blue-600",
            iconBg: "bg-blue-50",
            iconColor: "text-blue-600",
            shadow: "shadow-blue-500/10",
          },
          {
            icon: AlertCircle,
            label: "Failed",
            value: stats.failed,
            gradient: "from-red-500 to-red-600",
            iconBg: "bg-red-50",
            iconColor: "text-red-600",
            shadow: "shadow-red-500/10",
          },
        ].map((stat, i) => (
          <div
            key={stat.label}
            className={`stat-card group animate-fade-in-up ${stat.shadow}`}
            style={{ animationDelay: `${i * 100}ms` }}
          >
            <div className="relative flex items-center gap-4">
              <div
                className={`rounded-xl ${stat.iconBg} p-3 group-hover:scale-110 transition-transform duration-300`}
              >
                <stat.icon className={`h-6 w-6 ${stat.iconColor}`} />
              </div>
              <div>
                <p className="text-3xl font-extrabold text-gray-900">
                  <AnimatedCounter target={stat.value} />
                </p>
                <p className="text-sm font-medium text-gray-500">
                  {stat.label}
                </p>
              </div>
            </div>
            {/* Subtle gradient bar at bottom */}
            <div
              className={`absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r ${stat.gradient} opacity-0 group-hover:opacity-100 transition-opacity duration-500 rounded-b-2xl`}
            />
          </div>
        ))}
      </div>

      {/* AI Features */}
      {meetings.length === 0 && !loading && !error && (
        <div
          className="mb-8 animate-fade-in-up"
          style={{ animationDelay: "400ms" }}
        >
          <h2 className="text-lg font-bold text-gray-900 mb-4">
            <Sparkles className="inline h-5 w-5 text-primary-500 mr-1.5 animate-bounce-subtle" />
            What AI Scribe Generates
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 stagger-children">
            {[
              {
                icon: "📋",
                title: "BRD / FRD",
                desc: "Complete requirements with use cases & acceptance criteria",
                color: "from-blue-500/10 to-blue-600/5 border-blue-200/60",
              },
              {
                icon: "🏃",
                title: "Agile Sprint Plan",
                desc: "User stories, sprint backlog, velocity targets",
                color: "from-green-500/10 to-green-600/5 border-green-200/60",
              },
              {
                icon: "🔍",
                title: "Competitor Analysis",
                desc: "SWOT analysis, feature matrix, market positioning",
                color:
                  "from-purple-500/10 to-purple-600/5 border-purple-200/60",
              },
              {
                icon: "🗺️",
                title: "Product Roadmap",
                desc: "12-month strategic roadmap with milestones",
                color:
                  "from-orange-500/10 to-orange-600/5 border-orange-200/60",
              },
              {
                icon: "🎨",
                title: "UI Wireframes",
                desc: "Layout specs, component design, responsive breakpoints",
                color: "from-pink-500/10 to-pink-600/5 border-pink-200/60",
              },
              {
                icon: "✅",
                title: "QA Validation",
                desc: "Cross-document consistency check & risk scoring",
                color: "from-teal-500/10 to-teal-600/5 border-teal-200/60",
              },
            ].map((item) => (
              <div
                key={item.title}
                className={`rounded-2xl bg-gradient-to-br ${item.color} border p-5 hover:shadow-md hover:-translate-y-0.5 transition-all duration-300 animate-fade-in-up`}
              >
                <span className="text-2xl mb-2 block">{item.icon}</span>
                <h3 className="font-bold text-gray-900 text-sm mb-1">
                  {item.title}
                </h3>
                <p className="text-xs text-gray-500 leading-relaxed">
                  {item.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="mb-6 rounded-2xl border border-amber-200 bg-gradient-to-r from-amber-50 to-orange-50 p-4 text-sm text-amber-800 animate-fade-in flex items-center gap-3">
          <AlertCircle className="h-5 w-5 text-amber-500 shrink-0" />
          {error}
        </div>
      )}

      {/* Meeting List */}
      <div className="animate-fade-in-up" style={{ animationDelay: "200ms" }}>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-gray-900 flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-primary-500" />
            Recent Meetings
          </h2>
          {meetings.length > 0 && (
            <Link
              href="/meetings/history"
              className="text-sm font-medium text-primary-600 hover:text-primary-700 flex items-center gap-1 transition-colors"
            >
              View all
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          )}
        </div>
        {loading ? (
          <div className="flex flex-col items-center justify-center py-16 gap-3">
            <div className="relative">
              <div className="h-12 w-12 rounded-full border-3 border-primary-100 border-t-primary-500 animate-spin" />
              <Sparkles className="h-4 w-4 text-primary-500 absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />
            </div>
            <span className="text-gray-400 text-sm animate-pulse-soft">
              Loading meetings...
            </span>
          </div>
        ) : meetings.length === 0 ? (
          <div className="card text-center py-16 border-dashed border-2 border-gray-200 bg-gradient-to-br from-white to-gray-50/50">
            <div className="relative inline-block mb-4">
              <div className="h-16 w-16 rounded-2xl bg-gradient-to-br from-primary-100 to-purple-100 flex items-center justify-center mx-auto animate-float">
                <Sparkles className="h-8 w-8 text-primary-500" />
              </div>
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-2">
              Ready to analyze your first meeting
            </h3>
            <p className="text-gray-500 mb-6 max-w-sm mx-auto">
              Paste a meeting transcript and watch AI generate complete project
              documentation in real-time.
            </p>
            <Link href="/meetings/new" className="btn-primary gap-2">
              <PlusCircle className="h-4 w-4" />
              Start Your First Analysis
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        ) : (
          <div className="space-y-3 stagger-children">
            {meetings.map((meeting) => (
              <div key={meeting.id} className="animate-fade-in-up">
                <MeetingCard
                  meeting={meeting}
                  onEdit={setEditTarget}
                  onDelete={(id) =>
                    setDeleteTarget(meetings.find((x) => x.id === id) ?? null)
                  }
                />
              </div>
            ))}
          </div>
        )}
      </div>

      {editTarget && (
        <EditModal
          title="Edit Meeting"
          subtitle={editTarget.project_name}
          fields={[
            {
              label: "Project Name",
              name: "project_name",
              value: editTarget.project_name,
              required: true,
              placeholder: "e.g., E-Commerce Redesign",
            },
            {
              label: "Client / Customer Name",
              name: "client_name",
              value: editTarget.client_name,
              required: true,
              placeholder: "e.g., Acme Corp",
            },
          ]}
          onSave={handleSaveEdit}
          onClose={() => setEditTarget(null)}
        />
      )}

      {deleteTarget && (
        <ConfirmModal
          title="Delete Meeting?"
          message={`This will permanently delete "${deleteTarget.project_name}" and all its AI-generated documents. This cannot be undone.`}
          confirmLabel="Delete Meeting"
          onConfirm={handleConfirmDelete}
          onClose={() => setDeleteTarget(null)}
        />
      )}
    </div>
  );
}
