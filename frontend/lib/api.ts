import axios from "axios";
import type {
  Meeting,
  MeetingCreate,
  MeetingUpdate,
  MeetingStatusResponse,
  MeetingListResponse,
  AllDocumentsResponse,
  Document,
  AgentProgress,
  ProcessRequest,
  ProcessResponse,
  QAProject,
  QAProjectCreate,
  QAProjectUpdate,
  QAProjectListResponse,
  TestCase,
  TestCaseListResponse,
  TestCaseUpdate,
  TestCaseAttachment,
  QAAnalytics,
  QARun,
  AIGenerateResponse,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    "Content-Type": "application/json",
  },
});

// ── Meetings ────────────────────────────────────────────

export async function startMeeting(data: MeetingCreate): Promise<Meeting> {
  const res = await api.post<Meeting>("/meetings/start", data);
  return res.data;
}

export async function getMeetingHistory(
  skip = 0,
  limit = 20,
): Promise<MeetingListResponse> {
  const res = await api.get<MeetingListResponse>("/meetings/history", {
    params: { skip, limit },
  });
  return res.data;
}

export async function getMeeting(meetingId: string): Promise<Meeting> {
  const res = await api.get<Meeting>(`/meetings/${meetingId}`);
  return res.data;
}

export async function updateMeeting(
  meetingId: string,
  data: MeetingUpdate,
): Promise<Meeting> {
  const res = await api.patch<Meeting>(`/meetings/${meetingId}`, data);
  return res.data;
}

export async function deleteMeeting(meetingId: string): Promise<void> {
  await api.delete(`/meetings/${meetingId}`);
}

export async function getMeetingStatus(
  meetingId: string,
): Promise<MeetingStatusResponse> {
  const res = await api.get<MeetingStatusResponse>(
    `/meetings/${meetingId}/status`,
  );
  return res.data;
}

export async function triggerProcessing(
  meetingId: string,
  data?: ProcessRequest,
): Promise<ProcessResponse> {
  const res = await api.post<ProcessResponse>(
    `/meetings/${meetingId}/process`,
    data || {},
  );
  return res.data;
}

export async function uploadTranscript(
  meetingId: string,
  transcript: string,
): Promise<ProcessResponse> {
  const res = await api.post<ProcessResponse>(
    `/meetings/${meetingId}/upload-transcript`,
    { transcript },
  );
  return res.data;
}

// ── Documents ───────────────────────────────────────────

export async function getAllDocuments(
  meetingId: string,
): Promise<AllDocumentsResponse> {
  const res = await api.get<AllDocumentsResponse>(`/documents/${meetingId}`);
  return res.data;
}

export async function getDocument(
  meetingId: string,
  docType: string,
): Promise<Document> {
  const res = await api.get<Document>(`/documents/${meetingId}/${docType}`);
  return res.data;
}

export async function updateDocument(
  docId: string,
  content: string,
): Promise<Document> {
  const res = await api.patch<Document>(`/documents/${docId}`, { content });
  return res.data;
}

// ── Agents ──────────────────────────────────────────────

export async function getAgentProgress(
  meetingId: string,
): Promise<AgentProgress> {
  const res = await api.get<AgentProgress>(`/agents/${meetingId}/progress`);
  return res.data;
}

// ── Health ──────────────────────────────────────────────

export async function checkHealth(): Promise<{ status: string }> {
  const res = await api.get<{ status: string }>("/health");
  return res.data;
}

export interface ConfigStatus {
  openai_configured: boolean;
  recall_configured: boolean;
  paste_mode_ready: boolean;
  zoom_bot_ready: boolean;
  demo_mode: boolean;
}

export async function getConfigStatus(): Promise<ConfigStatus> {
  const res = await api.get<ConfigStatus>("/config/status");
  return res.data;
}

// ── QA Module ───────────────────────────────────────────

export async function getQAProjects(
  skip = 0,
  limit = 20,
): Promise<QAProjectListResponse> {
  const res = await api.get<QAProjectListResponse>("/qa/projects", {
    params: { skip, limit },
  });
  return res.data;
}

export async function createQAProject(
  data: QAProjectCreate,
): Promise<QAProject> {
  const res = await api.post<QAProject>("/qa/projects", data);
  return res.data;
}

export async function updateQAProject(
  projectId: string,
  data: QAProjectUpdate,
): Promise<QAProject> {
  const res = await api.patch<QAProject>(`/qa/projects/${projectId}`, data);
  return res.data;
}

export async function getQAProject(projectId: string): Promise<QAProject> {
  const res = await api.get<QAProject>(`/qa/projects/${projectId}`);
  return res.data;
}

export async function deleteQAProject(projectId: string): Promise<void> {
  await api.delete(`/qa/projects/${projectId}`);
}

export async function generateTestCases(
  projectId: string,
  content?: string,
): Promise<AIGenerateResponse> {
  const res = await api.post<AIGenerateResponse>(
    `/qa/projects/${projectId}/generate`,
    { content },
  );
  return res.data;
}

export async function uploadMarkdownFile(
  projectId: string,
  file: File,
): Promise<AIGenerateResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await api.post<AIGenerateResponse>(
    `/qa/projects/${projectId}/upload-md`,
    formData,
    {
      headers: { "Content-Type": "multipart/form-data" },
    },
  );
  return res.data;
}

export async function getTestCases(
  projectId: string,
  params?: { category?: string; status?: string; severity?: string },
): Promise<TestCaseListResponse> {
  const res = await api.get<TestCaseListResponse>(
    `/qa/projects/${projectId}/cases`,
    { params },
  );
  return res.data;
}

export async function getTestCase(
  projectId: string,
  caseId: string,
): Promise<TestCase> {
  const res = await api.get<TestCase>(
    `/qa/projects/${projectId}/cases/${caseId}`,
  );
  return res.data;
}

export async function updateTestCase(
  projectId: string,
  caseId: string,
  data: TestCaseUpdate,
): Promise<TestCase> {
  const res = await api.patch<TestCase>(
    `/qa/projects/${projectId}/cases/${caseId}`,
    data,
  );
  return res.data;
}

export async function bulkUpdateTestCases(
  projectId: string,
  caseIds: string[],
  status: string,
): Promise<void> {
  await api.post(`/qa/projects/${projectId}/cases/bulk-update`, {
    test_case_ids: caseIds,
    status,
  });
}

export async function uploadAttachment(
  projectId: string,
  caseId: string,
  file: File,
  caption?: string,
): Promise<TestCaseAttachment> {
  const formData = new FormData();
  formData.append("file", file);
  if (caption) formData.append("caption", caption);
  const res = await api.post<TestCaseAttachment>(
    `/qa/projects/${projectId}/cases/${caseId}/attachments`,
    formData,
    { headers: { "Content-Type": "multipart/form-data" } },
  );
  return res.data;
}

export async function deleteAttachment(
  projectId: string,
  caseId: string,
  attachmentId: string,
): Promise<void> {
  await api.delete(
    `/qa/projects/${projectId}/cases/${caseId}/attachments/${attachmentId}`,
  );
}

export async function getQAAnalytics(projectId: string): Promise<QAAnalytics> {
  const res = await api.get<QAAnalytics>(`/qa/projects/${projectId}/analytics`);
  return res.data;
}

export async function createQARun(projectId: string): Promise<QARun> {
  const res = await api.post<QARun>(`/qa/projects/${projectId}/runs`);
  return res.data;
}

export async function getQARuns(projectId: string): Promise<QARun[]> {
  const res = await api.get<QARun[]>(`/qa/projects/${projectId}/runs`);
  return res.data;
}

export function getExportUrl(
  projectId: string,
  format: "markdown" | "pdf" | "docx",
): string {
  return `${API_BASE}/qa/projects/${projectId}/export?format=${format}`;
}

export default api;
