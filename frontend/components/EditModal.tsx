"use client";

import { useState } from "react";
import { X, Loader2, Save } from "lucide-react";

export interface FieldDef {
  label: string;
  name: string;
  value: string;
  multiline?: boolean;
  placeholder?: string;
  required?: boolean;
  type?: "text" | "select";
  options?: { label: string; value: string }[];
}

interface EditModalProps {
  title: string;
  subtitle?: string;
  fields: FieldDef[];
  onSave: (data: Record<string, string>) => Promise<void>;
  onClose: () => void;
  accentColor?: "primary" | "emerald";
}

export default function EditModal({
  title,
  subtitle,
  fields,
  onSave,
  onClose,
  accentColor = "primary",
}: EditModalProps) {
  const [values, setValues] = useState<Record<string, string>>(
    Object.fromEntries(fields.map((f) => [f.name, f.value])),
  );
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const btnClass =
    accentColor === "emerald"
      ? "bg-gradient-to-r from-emerald-600 to-teal-600 shadow-emerald-500/20"
      : "bg-gradient-to-r from-primary-600 to-primary-700 shadow-primary-500/20";

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSave(values);
      onClose();
    } catch (err: any) {
      setError(err?.response?.data?.detail || err?.message || "Save failed.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      style={{ background: "rgba(0,0,0,0.35)" }}
      onClick={(e) => e.target === e.currentTarget && onClose()}
    >
      <div className="w-full max-w-md bg-white rounded-2xl shadow-2xl border border-gray-100 animate-fade-in-up">
        {/* Header */}
        <div className="flex items-start justify-between px-6 pt-5 pb-4 border-b border-gray-100">
          <div>
            <h2 className="text-base font-bold text-gray-900">{title}</h2>
            {subtitle && (
              <p className="text-xs text-gray-500 mt-0.5">{subtitle}</p>
            )}
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-gray-400 hover:text-gray-700 hover:bg-gray-100 transition-all"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="px-6 py-5 space-y-4">
          {fields.map((f) => (
            <div key={f.name}>
              <label className="block text-xs font-medium text-gray-600 mb-1.5">
                {f.label}
                {f.required && <span className="text-red-400 ml-0.5">*</span>}
              </label>
              {f.type === "select" ? (
                <select
                  value={values[f.name]}
                  onChange={(e) =>
                    setValues((prev) => ({ ...prev, [f.name]: e.target.value }))
                  }
                  className="input"
                >
                  {f.options?.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              ) : f.multiline ? (
                <textarea
                  value={values[f.name]}
                  onChange={(e) =>
                    setValues((prev) => ({ ...prev, [f.name]: e.target.value }))
                  }
                  rows={3}
                  placeholder={f.placeholder}
                  className="input resize-none"
                />
              ) : (
                <input
                  type="text"
                  required={f.required}
                  value={values[f.name]}
                  onChange={(e) =>
                    setValues((prev) => ({ ...prev, [f.name]: e.target.value }))
                  }
                  placeholder={f.placeholder}
                  className="input"
                />
              )}
            </div>
          ))}

          {error && (
            <p className="text-xs text-red-500 bg-red-50 border border-red-100 rounded-lg px-3 py-2">
              {error}
            </p>
          )}

          <div className="flex gap-3 pt-1">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-600 hover:bg-gray-50 transition-all"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving}
              className={`flex-1 flex items-center justify-center gap-2 rounded-xl ${btnClass} px-4 py-2.5 text-sm font-semibold text-white shadow-md hover:shadow-lg transition-all disabled:opacity-60`}
            >
              {saving ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Save className="h-4 w-4" />
              )}
              {saving ? "Saving…" : "Save Changes"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
