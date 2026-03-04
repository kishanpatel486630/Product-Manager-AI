"use client";

import { useEffect, useState } from "react";
import MeetingCard from "@/components/MeetingCard";
import EditModal from "@/components/EditModal";
import ConfirmModal from "@/components/ConfirmModal";
import { getMeetingHistory, updateMeeting, deleteMeeting } from "@/lib/api";
import type { Meeting, MeetingUpdate } from "@/lib/types";
import { Bot } from "lucide-react";

export default function MeetingHistoryPage() {
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [loading, setLoading] = useState(true);
  const [editTarget, setEditTarget] = useState<Meeting | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Meeting | null>(null);

  useEffect(() => {
    getMeetingHistory(0, 100)
      .then((data) => setMeetings(data.meetings))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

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
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Meeting History</h1>

      {loading ? (
        <div className="flex items-center justify-center py-12">
          <span className="spinner text-primary-500" />
          <span className="ml-3 text-gray-500">Loading...</span>
        </div>
      ) : meetings.length === 0 ? (
        <div className="card text-center py-12">
          <Bot className="h-12 w-12 text-gray-300 mx-auto mb-3" />
          <p className="text-gray-500">No meetings found.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {meetings.map((m) => (
            <MeetingCard
              key={m.id}
              meeting={m}
              onEdit={setEditTarget}
              onDelete={(id) =>
                setDeleteTarget(meetings.find((x) => x.id === id) ?? null)
              }
            />
          ))}
        </div>
      )}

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
