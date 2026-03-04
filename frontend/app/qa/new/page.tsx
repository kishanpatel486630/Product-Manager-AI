"use client";

import { useState, useRef } from "react";
import { useRouter } from "next/navigation";
import {
  FlaskConical,
  Upload,
  FileText,
  Link2,
  Sparkles,
  ArrowLeft,
  Loader2,
  CheckCircle2,
} from "lucide-react";
import { cn } from "@/lib/utils";
import {
  createQAProject,
  generateTestCases,
  uploadMarkdownFile,
} from "@/lib/api";

type InputMode = "upload" | "paste" | "meeting";

export default function NewQAPage() {
  const router = useRouter();
  const fileRef = useRef<HTMLInputElement>(null);
  const [mode, setMode] = useState<InputMode>("upload");
  const [name, setName] = useState("");
  const [version, setVersion] = useState("1.0");
  const [description, setDescription] = useState("");
  const [meetingId, setMeetingId] = useState("");
  const [pastedContent, setPastedContent] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState(1); // 1=create, 2=generating

  async function handleSubmit() {
    if (!name.trim()) return;
    setLoading(true);
    try {
      // Step 1: Create project
      const project = await createQAProject({
        name,
        version,
        description: description || undefined,
        meeting_id: meetingId || undefined,
      });

      setStep(2);

      // Step 2: Generate test cases
      if (mode === "upload" && selectedFile) {
        await uploadMarkdownFile(project.id, selectedFile);
      } else if (mode === "paste" && pastedContent.trim()) {
        await generateTestCases(project.id, pastedContent);
      } else {
        // Generate from description / meeting link
        await generateTestCases(project.id, description || `Project: ${name}`);
      }

      router.push(`/qa/${project.id}`);
    } catch (err) {
      console.error("Failed to create QA project:", err);
      setLoading(false);
      setStep(1);
    }
  }

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-2xl mx-auto">
        {/* Back */}
        <button
          onClick={() => router.push("/qa")}
          className="flex items-center gap-2 text-gray-500 hover:text-gray-900 text-sm mb-6 transition-colors"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to QA Reports
        </button>

        {/* Header */}
        <div className="flex items-center gap-3 mb-8 animate-fade-in">
          <div className="h-12 w-12 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-500 flex items-center justify-center shadow-lg shadow-emerald-500/30">
            <FlaskConical className="h-6 w-6 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              New QA Analysis
            </h1>
            <p className="text-sm text-gray-500">
              Upload requirements to auto-generate test cases
            </p>
          </div>
        </div>

        {step === 2 ? (
          <div className="card p-12 text-center animate-fade-in-up">
            <div className="h-16 w-16 mx-auto rounded-2xl bg-gradient-to-br from-emerald-500/20 to-teal-500/20 flex items-center justify-center mb-4 animate-pulse-soft">
              <Sparkles className="h-8 w-8 text-emerald-400" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              AI is generating test cases...
            </h3>
            <p className="text-gray-500 mb-4">
              Analyzing your requirements and creating comprehensive test
              scenarios
            </p>
            <Loader2 className="h-6 w-6 text-emerald-400 animate-spin mx-auto" />
          </div>
        ) : (
          <div className="space-y-6 animate-fade-in-up">
            {/* Project Details */}
            <div className="card p-6">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">
                Project Details
              </h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1.5">
                    Project Name *
                  </label>
                  <input
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="e.g., E-Commerce Checkout Flow"
                    className="input"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-medium text-gray-600 mb-1.5">
                      Version
                    </label>
                    <input
                      type="text"
                      value={version}
                      onChange={(e) => setVersion(e.target.value)}
                      className="input"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-gray-600 mb-1.5">
                      Link to Meeting (optional)
                    </label>
                    <input
                      type="text"
                      value={meetingId}
                      onChange={(e) => setMeetingId(e.target.value)}
                      placeholder="Meeting ID"
                      className="input"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1.5">
                    Description
                  </label>
                  <textarea
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    rows={2}
                    placeholder="Brief description of what you're testing..."
                    className="input resize-none"
                  />
                </div>
              </div>
            </div>

            {/* Input Mode */}
            <div className="card p-6">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">
                Requirements Source
              </h3>
              <div className="grid grid-cols-3 gap-3 mb-6">
                {[
                  { id: "upload" as const, label: "Upload .md", icon: Upload },
                  {
                    id: "paste" as const,
                    label: "Paste Content",
                    icon: FileText,
                  },
                  {
                    id: "meeting" as const,
                    label: "From Meeting",
                    icon: Link2,
                  },
                ].map((opt) => (
                  <button
                    key={opt.id}
                    onClick={() => setMode(opt.id)}
                    className={cn(
                      "flex flex-col items-center gap-2 rounded-xl p-4 border transition-all duration-200",
                      mode === opt.id
                        ? "border-emerald-500 bg-emerald-50 text-emerald-700"
                        : "border-gray-200 bg-white text-gray-500 hover:border-gray-300 hover:text-gray-700",
                    )}
                  >
                    <opt.icon className="h-5 w-5" />
                    <span className="text-xs font-medium">{opt.label}</span>
                  </button>
                ))}
              </div>

              {mode === "upload" && (
                <div
                  onClick={() => fileRef.current?.click()}
                  className="border-2 border-dashed border-gray-200 rounded-xl p-8 text-center cursor-pointer hover:border-emerald-400 hover:bg-emerald-50/50 transition-all"
                >
                  <input
                    ref={fileRef}
                    type="file"
                    accept=".md,.txt,.markdown"
                    className="hidden"
                    onChange={(e) =>
                      setSelectedFile(e.target.files?.[0] || null)
                    }
                  />
                  {selectedFile ? (
                    <div className="flex items-center justify-center gap-2 text-emerald-600">
                      <CheckCircle2 className="h-5 w-5" />
                      <span className="text-sm font-medium">
                        {selectedFile.name}
                      </span>
                    </div>
                  ) : (
                    <>
                      <Upload className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                      <p className="text-sm text-gray-500">
                        Drop your .md file here or click to browse
                      </p>
                      <p className="text-xs text-gray-400 mt-1">
                        Markdown, text files supported
                      </p>
                    </>
                  )}
                </div>
              )}

              {mode === "paste" && (
                <textarea
                  value={pastedContent}
                  onChange={(e) => setPastedContent(e.target.value)}
                  rows={10}
                  placeholder="Paste your requirements document content here...&#10;&#10;# Feature: User Authentication&#10;## Requirements:&#10;- Users should be able to log in with email/password&#10;- Password reset via email..."
                  className="input resize-none font-mono"
                />
              )}

              {mode === "meeting" && (
                <div className="text-center p-6">
                  <Link2 className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                  <p className="text-sm text-gray-500 mb-2">
                    Test cases will be generated from the meeting transcript
                  </p>
                  <p className="text-xs text-gray-400">
                    Enter the Meeting ID above, or leave empty to use the
                    project description
                  </p>
                </div>
              )}
            </div>

            {/* Submit */}
            <button
              onClick={handleSubmit}
              disabled={!name.trim() || loading}
              className={cn(
                "w-full flex items-center justify-center gap-2 rounded-xl px-6 py-3.5 text-sm font-semibold text-white transition-all duration-300",
                name.trim() && !loading
                  ? "bg-gradient-to-r from-emerald-600 to-teal-600 shadow-lg shadow-emerald-500/25 hover:shadow-xl hover:shadow-emerald-500/30 hover:-translate-y-0.5"
                  : "bg-gray-300 cursor-not-allowed opacity-60",
              )}
            >
              {loading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Sparkles className="h-4 w-4" />
              )}
              {loading ? "Creating..." : "Generate Test Cases with AI"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
