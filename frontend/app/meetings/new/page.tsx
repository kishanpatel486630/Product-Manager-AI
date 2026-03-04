"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import {
  Bot,
  Link2,
  User,
  Briefcase,
  ArrowRight,
  FileText,
  AlertTriangle,
  AlertCircle,
  CheckCircle,
  Sparkles,
  Zap,
} from "lucide-react";
import { startMeeting, triggerProcessing, getConfigStatus } from "@/lib/api";
import type { ConfigStatus } from "@/lib/api";

export default function NewMeetingPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"zoom" | "paste">("paste");
  const [form, setForm] = useState({
    zoom_meeting_url: "",
    client_name: "",
    project_name: "",
    bot_name: "AI Scribe",
  });
  const [transcript, setTranscript] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [config, setConfig] = useState<ConfigStatus | null>(null);

  useEffect(() => {
    getConfigStatus()
      .then(setConfig)
      .catch(() => null);
  }, []);

  const handleSubmitZoom = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const meeting = await startMeeting(form);
      router.push(`/meetings/${meeting.id}`);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Failed to start meeting. Check your API connection and Recall.ai key.",
      );
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitTranscript = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!transcript.trim()) {
      setError("Please paste a meeting transcript.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      // Create meeting first, then upload transcript
      const meeting = await startMeeting({
        zoom_meeting_url: "manual://paste-transcript",
        client_name: form.client_name || "Client",
        project_name: form.project_name || "Project",
      });
      // Trigger processing with pasted transcript
      await triggerProcessing(meeting.id, { transcript });
      router.push(`/meetings/${meeting.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to process transcript.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto animate-fade-in">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-primary-500 to-purple-600 flex items-center justify-center shadow-lg shadow-primary-500/30">
            <Sparkles className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-extrabold text-gray-900">
              New Analysis
            </h1>
            <p className="text-gray-500 text-sm">
              Launch your AI bot into a Zoom call or paste a transcript
              directly.
            </p>
          </div>
        </div>
      </div>

      {/* Config / Demo status banner */}
      {config && (
        <div
          className={`mb-6 rounded-2xl border p-4 text-sm animate-fade-in-up ${
            config.demo_mode
              ? "bg-gradient-to-r from-amber-50 to-orange-50 border-amber-200/60"
              : "bg-gradient-to-r from-green-50 to-emerald-50 border-green-200/60"
          }`}
        >
          {config.demo_mode ? (
            <div className="flex items-start gap-3">
              <Zap className="h-5 w-5 text-amber-500 mt-0.5 shrink-0" />
              <div>
                <p className="font-bold text-amber-800 mb-1">
                  🎮 Demo Mode — No API Keys Needed
                </p>
                <p className="text-amber-700/80 text-xs">
                  AI outputs will be simulated with realistic mock data. The
                  full processing pipeline runs with visual progress tracking.
                  Add your OpenAI key to{" "}
                  <code className="bg-amber-100 px-1 rounded text-amber-800">
                    backend/.env
                  </code>{" "}
                  for real AI.
                </p>
              </div>
            </div>
          ) : (
            <div className="space-y-2">
              <p className="font-semibold text-green-800 flex items-center gap-2">
                <CheckCircle className="h-4 w-4 text-green-500" />
                API Keys Configured — Live Mode
              </p>
              <div className="flex gap-4 text-xs">
                <span className="flex items-center gap-1 text-green-700">
                  <CheckCircle className="h-3 w-3" /> OpenAI
                </span>
                <span
                  className={`flex items-center gap-1 ${config.recall_configured ? "text-green-700" : "text-amber-600"}`}
                >
                  {config.recall_configured ? (
                    <CheckCircle className="h-3 w-3" />
                  ) : (
                    <AlertTriangle className="h-3 w-3" />
                  )}
                  Recall.ai {!config.recall_configured && "(Zoom bot disabled)"}
                </span>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Mode Toggle */}
      <div
        className="flex gap-2 mb-6 animate-fade-in-up"
        style={{ animationDelay: "100ms" }}
      >
        <button
          onClick={() => setMode("paste")}
          className={`flex-1 flex items-center justify-center gap-2 rounded-xl py-3.5 text-sm font-semibold transition-all duration-300 border ${
            mode === "paste"
              ? "bg-gradient-to-r from-primary-50 to-purple-50 border-primary-300 text-primary-700 shadow-md shadow-primary-500/10"
              : "bg-white/80 border-gray-200 text-gray-500 hover:bg-gray-50 hover:border-gray-300"
          }`}
        >
          <FileText className="h-4 w-4" />
          Paste Transcript
          {config?.demo_mode && (
            <span className="text-[10px] bg-amber-100 text-amber-700 px-1.5 py-0.5 rounded-full font-bold">
              DEMO OK
            </span>
          )}
        </button>
        <button
          onClick={() => setMode("zoom")}
          className={`flex-1 flex items-center justify-center gap-2 rounded-xl py-3.5 text-sm font-semibold transition-all duration-300 border ${
            mode === "zoom"
              ? "bg-gradient-to-r from-primary-50 to-purple-50 border-primary-300 text-primary-700 shadow-md shadow-primary-500/10"
              : "bg-white/80 border-gray-200 text-gray-500 hover:bg-gray-50 hover:border-gray-300"
          }`}
        >
          <Bot className="h-4 w-4" />
          Join Zoom Meeting
        </button>
      </div>

      {/* Error */}
      {error && (
        <div className="mb-4 rounded-xl border border-red-200 bg-gradient-to-r from-red-50 to-rose-50 p-4 text-sm text-red-700 animate-fade-in-up flex items-start gap-2">
          <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" />
          {error}
        </div>
      )}

      {/* Zoom Mode Form */}
      {mode === "zoom" && (
        <form
          onSubmit={handleSubmitZoom}
          className="card space-y-5 animate-fade-in-up"
          style={{ animationDelay: "150ms" }}
        >
          <div>
            <label className="label flex items-center gap-1.5 text-gray-700 font-medium mb-1.5">
              <Link2 className="h-4 w-4 text-primary-500" />
              Zoom Meeting URL
            </label>
            <input
              type="url"
              className="input rounded-xl border-gray-200 focus:border-primary-400 focus:ring-2 focus:ring-primary-500/20 transition-all"
              placeholder="https://zoom.us/j/1234567890?pwd=..."
              value={form.zoom_meeting_url}
              onChange={(e) =>
                setForm({ ...form, zoom_meeting_url: e.target.value })
              }
              required
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label flex items-center gap-1.5 text-gray-700 font-medium mb-1.5">
                <User className="h-4 w-4 text-primary-500" />
                Client Name
              </label>
              <input
                type="text"
                className="input rounded-xl border-gray-200 focus:border-primary-400 focus:ring-2 focus:ring-primary-500/20 transition-all"
                placeholder="Acme Corp"
                value={form.client_name}
                onChange={(e) =>
                  setForm({ ...form, client_name: e.target.value })
                }
                required
              />
            </div>
            <div>
              <label className="label flex items-center gap-1.5 text-gray-700 font-medium mb-1.5">
                <Briefcase className="h-4 w-4 text-primary-500" />
                Project Name
              </label>
              <input
                type="text"
                className="input rounded-xl border-gray-200 focus:border-primary-400 focus:ring-2 focus:ring-primary-500/20 transition-all"
                placeholder="Task Manager App"
                value={form.project_name}
                onChange={(e) =>
                  setForm({ ...form, project_name: e.target.value })
                }
                required
              />
            </div>
          </div>
          <div>
            <label className="label flex items-center gap-1.5 text-gray-700 font-medium mb-1.5">
              <Bot className="h-4 w-4 text-primary-500" />
              Bot Display Name
            </label>
            <input
              type="text"
              className="input rounded-xl border-gray-200 focus:border-primary-400 focus:ring-2 focus:ring-primary-500/20 transition-all"
              placeholder="AI Scribe"
              value={form.bot_name}
              onChange={(e) => setForm({ ...form, bot_name: e.target.value })}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="btn-primary w-full gap-2 rounded-xl py-3.5 text-base font-semibold"
          >
            {loading ? (
              <span className="spinner" />
            ) : (
              <>
                <Bot className="h-5 w-5" />
                Launch AI Bot
                <ArrowRight className="h-4 w-4" />
              </>
            )}
          </button>
        </form>
      )}

      {/* Paste Transcript Mode */}
      {mode === "paste" && (
        <form
          onSubmit={handleSubmitTranscript}
          className="card space-y-5 animate-fade-in-up"
          style={{ animationDelay: "150ms" }}
        >
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label flex items-center gap-1.5 text-gray-700 font-medium mb-1.5">
                <User className="h-4 w-4 text-primary-500" />
                Client Name
              </label>
              <input
                type="text"
                className="input rounded-xl border-gray-200 focus:border-primary-400 focus:ring-2 focus:ring-primary-500/20 transition-all"
                placeholder="Acme Corp"
                value={form.client_name}
                onChange={(e) =>
                  setForm({ ...form, client_name: e.target.value })
                }
                required
              />
            </div>
            <div>
              <label className="label flex items-center gap-1.5 text-gray-700 font-medium mb-1.5">
                <Briefcase className="h-4 w-4 text-primary-500" />
                Project Name
              </label>
              <input
                type="text"
                className="input rounded-xl border-gray-200 focus:border-primary-400 focus:ring-2 focus:ring-primary-500/20 transition-all"
                placeholder="Task Manager App"
                value={form.project_name}
                onChange={(e) =>
                  setForm({ ...form, project_name: e.target.value })
                }
                required
              />
            </div>
          </div>
          <div>
            <label className="label flex items-center gap-1.5 text-gray-700 font-medium mb-1.5">
              <FileText className="h-4 w-4 text-primary-500" />
              Meeting Transcript
            </label>
            <textarea
              className="input h-64 font-mono text-sm resize-none rounded-xl border-gray-200 focus:border-primary-400 focus:ring-2 focus:ring-primary-500/20 transition-all"
              placeholder={
                "Paste your full meeting transcript here...\n\n[00:00] PM: Welcome everyone to today's discovery meeting...\n[00:15] Client: Thanks for having us. So we're looking to build..."
              }
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              required
            />
            <p className="text-xs text-gray-400 mt-2 flex items-center gap-1">
              <Sparkles className="h-3 w-3" />
              Paste the full conversation — our AI will extract everything
              automatically.
            </p>
          </div>
          <button
            type="submit"
            disabled={loading}
            className="btn-primary w-full gap-2 rounded-xl py-3.5 text-base font-semibold"
          >
            {loading ? (
              <span className="spinner" />
            ) : (
              <>
                <Sparkles className="h-5 w-5" />
                Process Transcript with AI
                <ArrowRight className="h-4 w-4" />
              </>
            )}
          </button>
        </form>
      )}
    </div>
  );
}
