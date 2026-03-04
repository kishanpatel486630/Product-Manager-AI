"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  FileText,
  KanbanSquare,
  Search,
  Map,
  Layout,
  ShieldCheck,
  ArrowLeft,
  Clock,
  Users,
  ExternalLink,
  AlertTriangle,
  RefreshCw,
  Sparkles,
  CheckCircle2,
  AlertCircle,
  BookOpen,
} from "lucide-react";
import ProcessingStatus from "@/components/ProcessingStatus";
import { getMeeting, getAllDocuments, triggerProcessing } from "@/lib/api";
import type { Meeting, AllDocumentsResponse } from "@/lib/types";
import { formatDate, getStatusColor, getStatusLabel } from "@/lib/utils";

const docLinks = [
  {
    key: "brd",
    label: "BRD / FRD",
    desc: "Business & Functional Requirements",
    icon: FileText,
    gradient: "from-blue-500 to-indigo-500",
    bg: "bg-blue-50",
  },
  {
    key: "agile",
    label: "Agile Plan",
    desc: "User Stories & Sprint Plan",
    icon: KanbanSquare,
    gradient: "from-emerald-500 to-teal-500",
    bg: "bg-emerald-50",
  },
  {
    key: "competitors",
    label: "Competitor Analysis",
    desc: "Market Research & Comparison",
    icon: Search,
    gradient: "from-purple-500 to-violet-500",
    bg: "bg-purple-50",
  },
  {
    key: "roadmap",
    label: "Roadmap",
    desc: "Project Timeline & Milestones",
    icon: Map,
    gradient: "from-orange-500 to-amber-500",
    bg: "bg-orange-50",
  },
  {
    key: "wireframes",
    label: "Wireframes",
    desc: "UI Descriptions & Layout Notes",
    icon: Layout,
    gradient: "from-pink-500 to-rose-500",
    bg: "bg-pink-50",
  },
  {
    key: "qa_notes",
    label: "QA Report",
    desc: "Test Cases & Quality Plan",
    icon: ShieldCheck,
    gradient: "from-teal-500 to-cyan-500",
    bg: "bg-teal-50",
  },
] as const;

export default function MeetingDetailPage() {
  const params = useParams();
  const meetingId = params.id as string;
  const [meeting, setMeeting] = useState<Meeting | null>(null);
  const [docs, setDocs] = useState<AllDocumentsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [retryTranscript, setRetryTranscript] = useState("");
  const [retrying, setRetrying] = useState(false);
  const [retryError, setRetryError] = useState("");

  const fetchData = useCallback(async () => {
    try {
      const [meetingData, docsData] = await Promise.all([
        getMeeting(meetingId),
        getAllDocuments(meetingId).catch(() => null),
      ]);
      setMeeting(meetingData);
      setDocs(docsData);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [meetingId]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleProcessingComplete = () => {
    fetchData();
  };

  const handleRetryWithTranscript = async () => {
    if (!retryTranscript.trim()) {
      setRetryError("Please paste a transcript before retrying.");
      return;
    }
    setRetrying(true);
    setRetryError("");
    try {
      await triggerProcessing(meetingId, { transcript: retryTranscript });
      await fetchData();
    } catch (err: any) {
      setRetryError(
        err.response?.data?.detail ||
          "Retry failed. Check your OPENAI_API_KEY in backend/.env",
      );
    } finally {
      setRetrying(false);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 animate-fade-in">
        <div className="relative">
          <span className="spinner text-primary-500 h-8 w-8" />
          <Sparkles className="absolute -top-1 -right-1 h-4 w-4 text-amber-400 animate-pulse-soft" />
        </div>
        <span className="mt-4 text-gray-500 font-medium">
          Loading meeting details...
        </span>
      </div>
    );
  }

  if (!meeting) {
    return (
      <div className="text-center py-20 animate-fade-in">
        <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gray-100 mb-4">
          <AlertCircle className="h-8 w-8 text-gray-400" />
        </div>
        <p className="text-gray-500 mb-3">Meeting not found.</p>
        <Link
          href="/"
          className="text-primary-600 hover:text-primary-700 font-medium hover:underline inline-flex items-center gap-1"
        >
          <ArrowLeft className="h-4 w-4" /> Go back to dashboard
        </Link>
      </div>
    );
  }

  const isProcessing = [
    "processing",
    "bot_joining",
    "in_progress",
    "transcribing",
  ].includes(meeting.status);
  const statusColors: Record<string, string> = {
    completed: "bg-gradient-to-r from-emerald-500 to-teal-500 text-white",
    processing:
      "bg-gradient-to-r from-primary-500 to-purple-500 text-white animate-pulse-soft",
    in_progress:
      "bg-gradient-to-r from-primary-500 to-purple-500 text-white animate-pulse-soft",
    failed: "bg-gradient-to-r from-red-500 to-rose-500 text-white",
    pending: "bg-gradient-to-r from-gray-400 to-gray-500 text-white",
  };

  return (
    <div className="animate-fade-in">
      {/* Back link */}
      <Link
        href="/"
        className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-primary-600 mb-6 transition-colors group"
      >
        <ArrowLeft className="h-4 w-4 transition-transform group-hover:-translate-x-0.5" />
        Back to Dashboard
      </Link>

      {/* Meeting Header */}
      <div className="relative card mb-6 overflow-hidden animate-fade-in-up">
        {/* Decorative gradient strip */}
        <div
          className={`absolute top-0 left-0 right-0 h-1 bg-gradient-to-r ${
            meeting.status === "completed"
              ? "from-emerald-500 to-teal-500"
              : meeting.status === "failed"
                ? "from-red-500 to-rose-500"
                : isProcessing
                  ? "from-primary-500 to-purple-500"
                  : "from-gray-300 to-gray-400"
          }`}
        />

        <div className="flex items-start justify-between pt-2">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <h1 className="text-2xl font-bold text-gray-900">
                {meeting.project_name}
              </h1>
              <span
                className={`rounded-full px-3 py-1 text-xs font-semibold ${statusColors[meeting.status] || "bg-gray-100 text-gray-600"}`}
              >
                {getStatusLabel(meeting.status)}
              </span>
            </div>
            <div className="flex items-center gap-5 text-sm text-gray-500">
              <span className="flex items-center gap-1.5">
                <Users className="h-4 w-4 text-primary-400" />
                {meeting.client_name}
              </span>
              <span className="flex items-center gap-1.5">
                <Clock className="h-4 w-4 text-primary-400" />
                {formatDate(meeting.created_at)}
              </span>
              {meeting.duration_minutes && (
                <span className="flex items-center gap-1.5">
                  <BookOpen className="h-4 w-4 text-primary-400" />
                  {meeting.duration_minutes} minutes
                </span>
              )}
            </div>
          </div>
          {meeting.status === "completed" && (
            <div className="flex items-center gap-1.5 text-emerald-600 bg-emerald-50 px-3 py-1.5 rounded-lg">
              <CheckCircle2 className="h-4 w-4" />
              <span className="text-xs font-semibold">All documents ready</span>
            </div>
          )}
        </div>
      </div>

      {/* Processing Status */}
      {isProcessing && (
        <div
          className="mb-6 animate-fade-in-up"
          style={{ animationDelay: "100ms" }}
        >
          <ProcessingStatus
            meetingId={meetingId}
            onComplete={handleProcessingComplete}
          />
        </div>
      )}

      {/* Document Links */}
      {meeting.status === "completed" && (
        <div className="animate-fade-in-up" style={{ animationDelay: "150ms" }}>
          <div className="flex items-center gap-2 mb-5">
            <Sparkles className="h-5 w-5 text-primary-500" />
            <h2 className="text-lg font-bold text-gray-900">
              Generated Documents
            </h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 stagger-children">
            {docLinks.map(
              ({ key, label, desc, icon: Icon, gradient, bg }, i) => {
                const doc = docs?.[key as keyof AllDocumentsResponse];
                const hasDoc =
                  doc && typeof doc === "object" && "content" in doc;
                return (
                  <Link
                    key={key}
                    href={
                      hasDoc ? `/meetings/${meetingId}/documents/${key}` : "#"
                    }
                    className={`group card flex items-center gap-4 transition-all duration-300 border ${
                      hasDoc
                        ? "hover:shadow-lg hover:-translate-y-1 hover:border-primary-200 cursor-pointer"
                        : "opacity-40 cursor-not-allowed"
                    }`}
                    style={{ animationDelay: `${i * 80}ms` }}
                  >
                    <div
                      className={`relative rounded-xl p-3 ${bg} transition-transform group-hover:scale-110`}
                    >
                      <Icon className="h-5 w-5 text-gray-700" />
                      {hasDoc && (
                        <div
                          className={`absolute -top-1 -right-1 h-3 w-3 rounded-full bg-gradient-to-r ${gradient} ring-2 ring-white`}
                        />
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className="text-sm font-semibold text-gray-900 group-hover:text-primary-700 transition-colors">
                        {label}
                      </h3>
                      <p className="text-xs text-gray-500 truncate">
                        {hasDoc ? desc : "Not generated"}
                      </p>
                    </div>
                    {hasDoc && (
                      <ExternalLink className="h-4 w-4 text-gray-300 group-hover:text-primary-500 transition-all group-hover:translate-x-0.5" />
                    )}
                  </Link>
                );
              },
            )}
          </div>
        </div>
      )}

      {/* Pending state */}
      {meeting.status === "pending" && (
        <div className="card text-center py-12 animate-fade-in-up">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-gray-100 mb-4">
            <Clock className="h-7 w-7 text-gray-400 animate-pulse-soft" />
          </div>
          <p className="text-gray-500 font-medium">
            This meeting is pending. The bot hasn&apos;t joined yet.
          </p>
        </div>
      )}

      {/* Failed state */}
      {meeting.status === "failed" && (
        <div
          className="space-y-5 animate-fade-in-up"
          style={{ animationDelay: "100ms" }}
        >
          {/* Error explanation */}
          <div className="card border-red-200/50 bg-gradient-to-r from-red-50 to-rose-50 overflow-hidden relative">
            <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-red-500 to-rose-500" />
            <div className="flex items-start gap-3 pt-2">
              <div className="flex-shrink-0 p-2 bg-red-100 rounded-xl">
                <AlertTriangle className="h-5 w-5 text-red-500" />
              </div>
              <div>
                <p className="font-bold text-red-700 text-base">
                  Processing Failed
                </p>
                <p className="text-sm text-red-600 mt-1.5 leading-relaxed">
                  {meeting.zoom_meeting_url?.startsWith("manual://")
                    ? "The AI processing failed. This is usually because OPENAI_API_KEY is not set in backend/.env."
                    : "The Zoom bot couldn't join. This is because RECALL_API_KEY is not set in backend/.env. You can still process this meeting by pasting the transcript below."}
                </p>
                <div className="mt-4 text-xs bg-white/80 backdrop-blur border border-red-200/50 rounded-xl p-4 font-mono text-red-800 space-y-1.5">
                  <p className="font-semibold text-gray-700 font-sans mb-2.5 text-sm">
                    Quick fix — open{" "}
                    <code className="bg-red-100 px-1.5 py-0.5 rounded">
                      backend/.env
                    </code>{" "}
                    and set:
                  </p>
                  <p>
                    OPENAI_API_KEY=
                    <span className="text-emerald-700">
                      sk-proj-your-real-key-here
                    </span>
                  </p>
                  {!meeting.zoom_meeting_url?.startsWith("manual://") && (
                    <p>
                      RECALL_API_KEY=
                      <span className="text-emerald-700">
                        your-real-recall-key-here
                      </span>
                    </p>
                  )}
                  <p className="font-sans text-gray-500 mt-2 text-xs">
                    Then restart the backend server.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Retry with transcript */}
          <div className="card">
            <h3 className="font-bold text-gray-900 mb-1.5 flex items-center gap-2 text-base">
              <RefreshCw className="h-4 w-4 text-primary-600" />
              Retry — Paste Transcript Manually
            </h3>
            <p className="text-sm text-gray-500 mb-4 leading-relaxed">
              If you have the meeting transcript, paste it here and click retry.
              Only your{" "}
              <strong className="text-gray-700">OPENAI_API_KEY</strong> is
              needed for this step.
            </p>
            {retryError && (
              <div className="mb-4 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700 flex items-start gap-2">
                <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" />
                {retryError}
              </div>
            )}
            <textarea
              className="input h-48 font-mono text-sm resize-none rounded-xl border-gray-200 focus:border-primary-400 focus:ring-2 focus:ring-primary-500/20 transition-all mb-4"
              placeholder={
                "[00:00] Client: Hi, thanks for joining us today. We're looking to build a task management app...\n[00:15] PM: Great, can you tell me more about your current workflow?"
              }
              value={retryTranscript}
              onChange={(e) => setRetryTranscript(e.target.value)}
            />
            <button
              onClick={handleRetryWithTranscript}
              disabled={retrying}
              className="btn-primary gap-2 rounded-xl"
            >
              {retrying ? (
                <span className="spinner" />
              ) : (
                <>
                  <RefreshCw className="h-4 w-4" />
                  Process with AI
                </>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
