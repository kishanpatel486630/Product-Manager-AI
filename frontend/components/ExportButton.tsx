"use client";

import { Download } from "lucide-react";

interface ExportButtonProps {
  content: string;
  filename: string;
  label?: string;
}

export default function ExportButton({
  content,
  filename,
  label = "Export",
}: ExportButtonProps) {
  const handleExport = () => {
    // Export as markdown file
    const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${filename}.md`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <button onClick={handleExport} className="btn-secondary text-xs gap-1.5">
      <Download className="h-3.5 w-3.5" />
      {label}
    </button>
  );
}
