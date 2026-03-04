/**
 * QA-Sentinel AI API Service
 * Connects the frontend to the standalone QA-Sentinel model on port 8001.
 */

import axios from "axios";

const QA_AI_BASE = process.env.NEXT_PUBLIC_QA_AI_URL || "http://localhost:8001";

const qaAi = axios.create({
  baseURL: QA_AI_BASE,
  headers: { "Content-Type": "application/json" },
  timeout: 120_000, // 2 min — model inference can be slow
});

// ── Types ────────────────────────────────────────────────

export interface QAAiAnalyzeRequest {
  question: string;
  project_id?: string;
  session_id?: string;
  max_tokens?: number;
  temperature?: number;
  language?: "english" | "hindi" | "gujarati";
  platform_type?: string;
}

export interface QAAiAnalyzeResponse {
  answer: string;
  session_id: string;
  project_id?: string;
  stats: {
    test_cases?: number;
    gaps?: number;
    word_count?: number;
    [key: string]: unknown;
  };
}

export interface QAAiChatRequest {
  message: string;
  session_id?: string;
  project_id?: string;
}

export interface QAAiChatResponse {
  reply: string;
  session_id: string;
  history: { role: string; content: string }[];
  turn_count: number;
}

export interface QAAiUploadResponse {
  status: string;
  project_id: string;
  filename: string;
  chunks_indexed: number;
  word_count: number;
}

export interface QAAiHealthResponse {
  status: string;
  model_loaded?: boolean;
  rag_available?: boolean;
  uptime?: number;
}

export interface QAAiProject {
  id: string;
  stats: {
    chunks: number;
    files: string[];
    [key: string]: unknown;
  };
}

// ── API Functions ────────────────────────────────────────

/** Health check — is QA-Sentinel running? */
export async function qaAiHealth(): Promise<QAAiHealthResponse> {
  const res = await qaAi.get<QAAiHealthResponse>("/health");
  return res.data;
}

/** Main analysis: send spec/question, get test cases */
export async function qaAiAnalyze(
  data: QAAiAnalyzeRequest,
): Promise<QAAiAnalyzeResponse> {
  const res = await qaAi.post<QAAiAnalyzeResponse>("/api/analyze", data);
  return res.data;
}

/** Chat follow-up with session memory */
export async function qaAiChat(
  data: QAAiChatRequest,
): Promise<QAAiChatResponse> {
  const res = await qaAi.post<QAAiChatResponse>("/api/chat", data);
  return res.data;
}

/** Upload a project file for RAG context */
export async function qaAiUploadFile(
  projectId: string,
  file: File,
): Promise<QAAiUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await qaAi.post<QAAiUploadResponse>(
    `/api/upload/${projectId}`,
    formData,
    { headers: { "Content-Type": "multipart/form-data" } },
  );
  return res.data;
}

/** Upload raw text for RAG */
export async function qaAiUploadText(
  projectId: string,
  name: string,
  content: string,
): Promise<QAAiUploadResponse> {
  const res = await qaAi.post<QAAiUploadResponse>(
    `/api/upload/${projectId}/text`,
    null,
    { params: { name, content } },
  );
  return res.data;
}

/** List uploaded projects */
export async function qaAiListProjects(): Promise<{ projects: QAAiProject[] }> {
  const res = await qaAi.get<{ projects: QAAiProject[] }>("/api/projects");
  return res.data;
}

/** Delete a project from RAG store */
export async function qaAiDeleteProject(projectId: string): Promise<void> {
  await qaAi.delete(`/api/projects/${projectId}`);
}

/** Get chat history for a session */
export async function qaAiGetChatHistory(sessionId: string): Promise<{
  messages: { role: string; content: string }[];
  session_id: string;
}> {
  const res = await qaAi.get(`/api/chat/${sessionId}/history`);
  return res.data;
}

/** Clear a chat session */
export async function qaAiClearSession(sessionId: string): Promise<void> {
  await qaAi.delete(`/api/chat/${sessionId}`);
}

export default qaAi;
