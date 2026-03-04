// ── TypeScript Interfaces for the AI Requirements Dashboard ──

export interface Meeting {
  id: string;
  zoom_meeting_url: string;
  client_name: string;
  project_name: string;
  bot_id: string | null;
  status: MeetingStatus;
  duration_minutes: number | null;
  created_at: string;
  updated_at: string;
}

export type MeetingStatus =
  | "pending"
  | "bot_joining"
  | "in_progress"
  | "transcribing"
  | "processing"
  | "completed"
  | "failed";

export interface MeetingCreate {
  zoom_meeting_url: string;
  client_name: string;
  project_name: string;
  bot_name?: string;
}

export interface MeetingUpdate {
  client_name?: string;
  project_name?: string;
}

export interface MeetingStatusResponse {
  id: string;
  status: MeetingStatus;
  duration_minutes: number | null;
  transcript_ready: boolean;
}

export interface MeetingListResponse {
  meetings: Meeting[];
  total: number;
}

export interface Document {
  id: string;
  meeting_id: string;
  doc_type: DocType;
  content: string;
  version: number;
  created_at: string;
  updated_at: string;
}

export type DocType =
  | "brd"
  | "agile"
  | "competitors"
  | "roadmap"
  | "wireframes"
  | "qa_notes"
  | "briefing";

export interface AllDocumentsResponse {
  meeting_id: string;
  brd: Document | null;
  agile: Document | null;
  competitors: Document | null;
  roadmap: Document | null;
  wireframes: Document | null;
  qa_notes: Document | null;
  briefing: Document | null;
}

export interface AgentProgress {
  meeting_id: string;
  orchestrator: AgentStatus;
  requirements: AgentStatus;
  agile: AgentStatus;
  competitors: AgentStatus;
  roadmap: AgentStatus;
  wireframes: AgentStatus;
  qa: AgentStatus;
  overall_progress: number;
}

export type AgentStatus = "pending" | "running" | "completed" | "failed";

export interface ProcessRequest {
  transcript?: string;
}

export interface ProcessResponse {
  meeting_id: string;
  status: string;
  message: string;
}

// ── QA Module Types ─────────────────────────────────────

export type TestStatus =
  | "not_tested"
  | "passed"
  | "failed"
  | "blocked"
  | "skipped"
  | "in_progress";
export type TestSeverity = "critical" | "high" | "medium" | "low";
export type TestPriority = "p0" | "p1" | "p2" | "p3";
export type TestCategory =
  | "ui"
  | "api"
  | "e2e"
  | "workflow"
  | "performance"
  | "security"
  | "integration"
  | "regression";
export type QAProjectStatus =
  | "draft"
  | "in_progress"
  | "completed"
  | "archived";

export interface QAProject {
  id: string;
  name: string;
  version: string;
  description: string | null;
  meeting_id: string | null;
  source_filename: string | null;
  status: QAProjectStatus;
  total_cases: number;
  passed: number;
  failed: number;
  blocked: number;
  skipped: number;
  not_tested: number;
  pass_rate: number;
  created_at: string;
  updated_at: string;
}

export interface QAProjectCreate {
  name: string;
  version?: string;
  description?: string;
  meeting_id?: string;
}

export interface QAProjectUpdate {
  name?: string;
  version?: string;
  description?: string;
  status?: QAProjectStatus;
}

export interface QAProjectListResponse {
  projects: QAProject[];
  total: number;
}

export interface TestStepItem {
  step_number: number;
  action: string;
  expected: string;
}

export interface TestCaseAttachment {
  id: string;
  test_case_id: string;
  filename: string;
  file_url: string;
  file_type: string;
  caption: string | null;
  uploaded_at: string;
}

export interface TestCase {
  id: string;
  project_id: string;
  category: TestCategory;
  tc_number: string;
  title: string;
  description: string | null;
  preconditions: string | null;
  test_steps: TestStepItem[] | null;
  expected_result: string | null;
  actual_result: string | null;
  status: TestStatus;
  severity: TestSeverity;
  priority: TestPriority;
  tester_notes: string | null;
  ai_generated: boolean;
  attachments: TestCaseAttachment[];
  created_at: string;
  updated_at: string;
}

export interface TestCaseListResponse {
  test_cases: TestCase[];
  total: number;
  by_status: Record<string, number>;
  by_category: Record<string, number>;
}

export interface TestCaseUpdate {
  status?: TestStatus;
  actual_result?: string;
  tester_notes?: string;
  severity?: TestSeverity;
  priority?: TestPriority;
}

export interface CategoryStats {
  category: string;
  total: number;
  passed: number;
  failed: number;
  blocked: number;
  skipped: number;
  not_tested: number;
  pass_rate: number;
}

export interface SeverityStats {
  severity: string;
  total: number;
  passed: number;
  failed: number;
}

export interface QARun {
  id: string;
  project_id: string;
  version: string;
  run_date: string;
  total_cases: number;
  passed: number;
  failed: number;
  blocked: number;
  skipped: number;
  pass_rate: number;
  risk_level: string;
  summary: string | null;
  created_at: string;
}

export interface QAAnalytics {
  project_id: string;
  project_name: string;
  overall_progress: number;
  total_cases: number;
  passed: number;
  failed: number;
  blocked: number;
  skipped: number;
  not_tested: number;
  pass_rate: number;
  by_category: CategoryStats[];
  by_severity: SeverityStats[];
  trend: QARun[];
  risk_level: string;
  estimated_completion: string | null;
}

export interface AIGenerateResponse {
  project_id: string;
  test_cases_generated: number;
  categories: string[];
  message: string;
}
