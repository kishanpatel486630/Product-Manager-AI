"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import DocumentViewer from "@/components/DocumentViewer";
import ExportButton from "@/components/ExportButton";
import { getDocument } from "@/lib/api";
import type { Document } from "@/lib/types";

export default function WireframesPage() {
  const params = useParams();
  const meetingId = params.id as string;
  const [doc, setDoc] = useState<Document | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDocument(meetingId, "wireframes")
      .then(setDoc)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [meetingId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <span className="spinner text-primary-500" />
      </div>
    );
  }

  if (!doc) {
    return (
      <div className="text-center py-20">
        <p className="text-gray-500">Wireframe suggestions not found.</p>
        <Link
          href={`/meetings/${meetingId}`}
          className="text-primary-600 hover:underline mt-2 inline-block"
        >
          Back to meeting
        </Link>
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <Link
          href={`/meetings/${meetingId}`}
          className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Meeting
        </Link>
        <ExportButton
          content={doc.content}
          filename={`Wireframes_${meetingId}`}
          label="Export Wireframes"
        />
      </div>
      <DocumentViewer
        docId={doc.id}
        content={doc.content}
        title="Wireframe & UX Design Suggestions"
        onUpdate={(newContent) => setDoc({ ...doc, content: newContent })}
      />
    </div>
  );
}
