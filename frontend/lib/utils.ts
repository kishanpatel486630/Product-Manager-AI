import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    pending: "bg-gray-100 text-gray-700",
    bot_joining: "bg-yellow-100 text-yellow-700",
    in_progress: "bg-blue-100 text-blue-700",
    transcribing: "bg-purple-100 text-purple-700",
    processing: "bg-indigo-100 text-indigo-700",
    completed: "bg-green-100 text-green-700",
    failed: "bg-red-100 text-red-700",
    running: "bg-blue-100 text-blue-700",
  };
  return colors[status] || "bg-gray-100 text-gray-700";
}

export function getStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    pending: "Pending",
    bot_joining: "Bot Joining",
    in_progress: "In Progress",
    transcribing: "Transcribing",
    processing: "AI Processing",
    completed: "Completed",
    failed: "Failed",
    running: "Running",
  };
  return labels[status] || status;
}
