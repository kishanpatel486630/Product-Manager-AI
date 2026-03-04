"use client";

import Link from "next/link";
import {
  Calendar,
  Users,
  ArrowRight,
  Sparkles,
  AlertCircle,
  Loader2,
  Pencil,
  Trash2,
} from "lucide-react";
import type { Meeting } from "@/lib/types";
import { formatDate, getStatusColor, getStatusLabel } from "@/lib/utils";

interface MeetingCardProps {
  meeting: Meeting;
  onEdit?: (meeting: Meeting) => void;
  onDelete?: (id: string) => void;
}

const statusIcons: Record<string, React.ReactNode> = {
  completed: <Sparkles className="h-3.5 w-3.5" />,
  processing: <Loader2 className="h-3.5 w-3.5 animate-spin" />,
  in_progress: <Loader2 className="h-3.5 w-3.5 animate-spin" />,
  failed: <AlertCircle className="h-3.5 w-3.5" />,
};

export default function MeetingCard({ meeting, onEdit, onDelete }: MeetingCardProps) {
  return (
    <div className="group card hover:shadow-lg hover:border-primary-200/50 hover:-translate-y-0.5 transition-all duration-300">
      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2.5 mb-1.5">
            <h3 className="text-base font-bold text-gray-900 group-hover:text-primary-700 transition-colors truncate">
              {meeting.project_name}
            </h3>
            <span
              className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold flex-shrink-0 ${getStatusColor(
                meeting.status,
              )}`}
            >
              {statusIcons[meeting.status]}
              {getStatusLabel(meeting.status)}
            </span>
          </div>
          <p className="text-sm text-gray-500 mb-3 flex items-center gap-1.5">
            <Users className="h-3.5 w-3.5 text-gray-400 flex-shrink-0" />
            {meeting.client_name}
          </p>
          <div className="flex items-center gap-4 text-xs text-gray-400">
            <span className="flex items-center gap-1">
              <Calendar className="h-3.5 w-3.5" />
              {formatDate(meeting.created_at)}
            </span>
            {meeting.duration_minutes && (
              <span className="px-2 py-0.5 rounded-full bg-gray-100 text-gray-500 font-medium">
                {meeting.duration_minutes} min
              </span>
            )}
          </div>
        </div>
        <div className="flex items-center gap-1.5 flex-shrink-0 ml-4">
          {onEdit && (
            <button
              onClick={() => onEdit(meeting)}
              title="Edit meeting"
              className="p-1.5 rounded-lg text-gray-400 hover:text-primary-600 hover:bg-primary-50 transition-all"
            >
              <Pencil className="h-3.5 w-3.5" />
            </button>
          )}
          {onDelete && (
            <button
              onClick={() => onDelete(meeting.id)}
              title="Delete meeting"
              className="p-1.5 rounded-lg text-gray-400 hover:text-red-500 hover:bg-red-50 transition-all"
            >
              <Trash2 className="h-3.5 w-3.5" />
            </button>
          )}
          <Link
            href={`/meetings/${meeting.id}`}
            className="flex items-center gap-1 text-sm font-semibold text-primary-600 hover:text-primary-700 transition-all duration-200 group-hover:gap-2 rounded-lg hover:bg-primary-50 px-3 py-1.5"
          >
            View
            <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
          </Link>
        </div>
      </div>
    </div>
  );
}
