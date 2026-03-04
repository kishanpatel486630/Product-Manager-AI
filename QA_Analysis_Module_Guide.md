# 🧪 QA Analysis Report Module
### Complete Feature Design, Architecture & LLM Prompt Guide
> **Module:** QA Dashboard Extension | Stack: Next.js + FastAPI + GPT-4o

---

## Table of Contents
1. [Feature Overview](#1-feature-overview)
2. [Sidebar Integration Design](#2-sidebar-integration-design)
3. [QA Module Pages & Routes](#3-qa-module-pages--routes)
4. [Database Schema](#4-database-schema)
5. [FastAPI Endpoints](#5-fastapi-endpoints)
6. [LLM Prompts — QA Agent](#6-llm-prompts--qa-agent)
7. [Test Case Tracker — UI Logic](#7-test-case-tracker--ui-logic)
8. [Photo Upload & Error Attachment](#8-photo-upload--error-attachment)
9. [Analytics & Progress Dashboard](#9-analytics--progress-dashboard)
10. [Final QA Report Generator](#10-final-qa-report-generator)
11. [Component Breakdown](#11-component-breakdown)
12. [Complete Folder Structure](#12-complete-folder-structure)

---

## 1. Feature Overview

The QA Analysis Report module adds a **full QA management system** inside the existing dashboard sidebar. It allows a solo PM/QA tester to:

- Upload any `.md` file (requirements, BRD, feature spec) and auto-generate test cases via GPT-4o
- Manually work through test cases one by one, marking Pass / Fail / Blocked / Skipped
- Attach error screenshots directly to failed test cases
- Track progress with a live analytics dashboard
- Export a complete, professionally formatted QA Report in PDF, Markdown, and DOCX

### Testing Categories Supported

| Category | Icon | Coverage |
|----------|------|----------|
| UI / Frontend Testing | 🖥️ | Visual layout, responsiveness, component behavior |
| API Testing | 🔌 | Endpoints, request/response, auth, error codes |
| Workflow / E2E Testing | 🔄 | Full user journeys from start to finish |
| Performance Testing | ⚡ | Load time, response speed, stress scenarios |
| Security Testing | 🔒 | Auth bypass, injection, data exposure, permissions |

### Test Case Status Options

| Status | Icon | Meaning |
|--------|------|---------|
| Pending | ⬜ | Not yet executed |
| Pass | ✅ | Test executed and passed |
| Fail | ❌ | Test executed and failed |
| Blocked | 🔶 | Cannot run due to dependency or environment issue |
| Skipped | ⏭️ | Intentionally skipped for this cycle |
| In Progress | 🔄 | Currently being tested |

### Severity Levels (for Failed Tests)

| Severity | Color | Meaning |
|----------|-------|---------|
| Critical | 🔴 Red | System crash, data loss, security breach — must fix before release |
| High | 🟠 Orange | Major feature broken, no workaround exists |
| Medium | 🟡 Yellow | Feature partially works, workaround exists |
| Low | 🟢 Green | Minor cosmetic or UX issue |

---

## 2. Sidebar Integration Design

### Sidebar Structure (Updated)

```
┌─────────────────────────┐
│  🤖 AI Dashboard        │
├─────────────────────────┤
│  📋 Meetings            │
│    └─ Meeting History   │
│    └─ New Meeting       │
├─────────────────────────┤
│  📄 Documents           │
│    └─ BRD / FRD         │
│    └─ Agile Plan        │
│    └─ Competitor Report │
│    └─ Dev Roadmap       │
│    └─ Wireframes        │
├─────────────────────────┤  ← NEW SECTION
│  🧪 QA Reports          │
│    └─ [Project Alpha]   │ ← Previously generated reports
│    └─ [Project Beta]    │
│    └─ [Project Gamma]   │
│    └─ ──────────────    │
│    └─ + Analyze More    │ ← Green "+" button
├─────────────────────────┤
│  ⚙️ Settings            │
└─────────────────────────┘
```

### Sidebar Component Behavior

**Existing Reports List:**
- Shows last 5 QA reports by project name + date
- Click any → opens that report's progress/analytics page
- Status badge next to each: `In Progress` / `Complete` / `Draft`

**"+ Analyze More" Button:**
- Opens a modal/drawer with two options:
  1. **Upload .md File** — paste or upload a markdown file for AI to analyze
  2. **Link to Meeting** — pick an existing meeting and generate QA from its BRD

```
┌──────────────────────────────────────────────┐
│  🧪 New QA Analysis                          │
├──────────────────────────────────────────────┤
│  Project Name: [___________________________] │
│  Version:      [___________________________] │
│  Description:  [___________________________] │
│                                              │
│  Source:                                     │
│  ○ Upload .md file  ○ Link to Meeting Report │
│                                              │
│  [  Drop .md file here or click to upload  ] │
│                                              │
│  Testing Categories to Generate:            │
│  ☑ UI Testing  ☑ API  ☑ E2E               │
│  ☑ Performance ☑ Security                  │
│                                              │
│  AI Behavior:                               │
│  ○ Generate new test cases from requirements│
│  ○ Extract existing test cases from file   │
│  ● Both                                    │
│                                            │
│           [Cancel]  [Generate Test Cases]  │
└──────────────────────────────────────────────┘
```

---

## 3. QA Module Pages & Routes

### Route Map

```
/qa                              → QA Home — list of all QA projects
/qa/new                          → New QA analysis (upload modal)
/qa/[project_id]                 → QA Project Overview + analytics
/qa/[project_id]/ui-testing      → UI test cases tracker
/qa/[project_id]/api-testing     → API test cases tracker
/qa/[project_id]/e2e-testing     → Workflow / E2E test cases tracker
/qa/[project_id]/performance     → Performance test cases tracker
/qa/[project_id]/security        → Security test cases tracker
/qa/[project_id]/report          → Final generated QA report (export page)
```

### Page Descriptions

#### `/qa/[project_id]` — Project Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│  🧪 Project Alpha QA  |  v1.2  |  [In Progress]  [Export ▼]│
├──────────────────┬──────────────────────────────────────────┤
│  PROGRESS        │  OVERALL COMPLETION                      │
│                  │  ████████████░░░░░░  68%                 │
│  ✅ Pass: 34     │                                          │
│  ❌ Fail: 12     │  [Donut Chart: Pass/Fail/Blocked/Skip]   │
│  🔶 Blocked: 5   │                                          │
│  ⏭️ Skipped: 3   │  Risk Level: 🟠 HIGH                    │
│  ⬜ Pending: 18  │  (Based on Critical/High failures)       │
├──────────────────┴──────────────────────────────────────────┤
│  TESTING CATEGORIES                                         │
│                                                             │
│  🖥️ UI Testing       ████████████████░░  82%  [Open →]     │
│  🔌 API Testing      ████████░░░░░░░░░░  45%  [Open →]     │
│  🔄 E2E Testing      ██████████████░░░░  72%  [Open →]     │
│  ⚡ Performance      ░░░░░░░░░░░░░░░░░░   0%  [Open →]     │
│  🔒 Security         ████░░░░░░░░░░░░░░  22%  [Open →]     │
├─────────────────────────────────────────────────────────────┤
│  RECENT FAILURES  (Critical & High only)                    │
│  ❌ TC-UI-012 | Login button unresponsive on mobile | 🔴    │
│  ❌ TC-API-007 | Auth token not invalidated on logout | 🔴  │
│  ❌ TC-E2E-003 | Checkout flow fails at payment step | 🟠   │
└─────────────────────────────────────────────────────────────┘
```

#### `/qa/[project_id]/ui-testing` — Test Case Tracker

```
┌─────────────────────────────────────────────────────────────┐
│  🖥️ UI / Frontend Testing   |  14/17 completed  |  82%     │
├─────────────────────────────────────────────────────────────┤
│  [Filter: All ▼]  [Sort: Priority ▼]  [+ Add Manual Test]  │
├────┬──────────────────────────────┬────────┬───────┬────────┤
│ #  │ Test Case                    │Priority│Status │Actions │
├────┼──────────────────────────────┼────────┼───────┼────────┤
│ 01 │ Login form renders correctly │  High  │  ✅   │ [View] │
│ 02 │ Password field masks input   │  High  │  ✅   │ [View] │
│ 03 │ Login button disabled when.. │  Med   │  ✅   │ [View] │
│ 04 │ Error msg shown on bad creds │  High  │  ❌🔴 │ [View] │
│ 05 │ Responsive on 375px mobile   │  High  │  🔄   │ [View] │
│ 06 │ Dark mode toggle works       │  Low   │  ⬜   │ [View] │
└────┴──────────────────────────────┴────────┴───────┴────────┘
```

#### Individual Test Case Detail View

```
┌─────────────────────────────────────────────────────────────┐
│  TC-UI-004 | Error message shown on bad credentials         │
│  Category: UI Testing  |  Priority: High  |  Status: ❌ Fail│
├─────────────────────────────────────────────────────────────┤
│  DESCRIPTION                                                │
│  Verify that when a user enters incorrect credentials,      │
│  a clear error message is displayed below the form.         │
├─────────────────────────────────────────────────────────────┤
│  PRECONDITIONS                                              │
│  - User is on the /login page                               │
│  - User has a valid account                                 │
├─────────────────────────────────────────────────────────────┤
│  TEST STEPS                                                 │
│  1. Enter an invalid email address                          │
│  2. Enter an incorrect password                             │
│  3. Click the "Login" button                                │
│  4. Observe the UI response                                 │
├─────────────────────────────────────────────────────────────┤
│  EXPECTED RESULT                                            │
│  Red error banner: "Invalid email or password. Try again."  │
├─────────────────────────────────────────────────────────────┤
│  ACTUAL RESULT (filled by tester)                           │
│  [No error message shown. Page just refreshes silently.]    │
├─────────────────────────────────────────────────────────────┤
│  SEVERITY:  🔴 Critical  🟠 High  🟡 Medium  🟢 Low        │
│             ──────────── ● ───────────────────────────      │
├─────────────────────────────────────────────────────────────┤
│  SCREENSHOTS / ATTACHMENTS                                  │
│  [+ Add Screenshot]  [+ Add Video]                          │
│  📸 error_screenshot_01.png  [Preview] [Remove]             │
│  📸 error_screenshot_02.png  [Preview] [Remove]             │
├─────────────────────────────────────────────────────────────┤
│  TESTER NOTES                                               │
│  [This happens only on Safari. Chrome works fine.]          │
├─────────────────────────────────────────────────────────────┤
│  MARK AS:  [✅ Pass] [❌ Fail] [🔶 Blocked] [⏭️ Skip]      │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. Database Schema

```sql
-- QA Projects table
CREATE TABLE qa_projects (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name          VARCHAR(255) NOT NULL,
  version       VARCHAR(50),
  description   TEXT,
  meeting_id    UUID REFERENCES meetings(id) ON DELETE SET NULL,
  source_file   TEXT,           -- stored .md content
  status        VARCHAR(50) DEFAULT 'in_progress',  -- draft | in_progress | complete
  created_at    TIMESTAMP DEFAULT NOW(),
  updated_at    TIMESTAMP DEFAULT NOW()
);

-- Test Cases table
CREATE TABLE test_cases (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id      UUID REFERENCES qa_projects(id) ON DELETE CASCADE,
  category        VARCHAR(50) NOT NULL,  -- ui | api | e2e | performance | security
  tc_number       VARCHAR(20),           -- TC-UI-001
  title           VARCHAR(500) NOT NULL,
  description     TEXT,
  preconditions   TEXT,
  test_steps      JSONB,                 -- [{step_number, action}]
  expected_result TEXT,
  actual_result   TEXT,
  status          VARCHAR(30) DEFAULT 'pending',  -- pending|pass|fail|blocked|skipped|in_progress
  severity        VARCHAR(20),           -- critical|high|medium|low (only when fail)
  priority        VARCHAR(20) DEFAULT 'medium',   -- critical|high|medium|low
  tester_notes    TEXT,
  ai_generated    BOOLEAN DEFAULT TRUE,
  created_at      TIMESTAMP DEFAULT NOW(),
  updated_at      TIMESTAMP DEFAULT NOW()
);

-- Test Case Attachments (screenshots/videos)
CREATE TABLE tc_attachments (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  test_case_id  UUID REFERENCES test_cases(id) ON DELETE CASCADE,
  filename      VARCHAR(255),
  file_url      TEXT,
  file_type     VARCHAR(50),    -- image/png | image/jpeg | video/mp4
  caption       TEXT,
  uploaded_at   TIMESTAMP DEFAULT NOW()
);

-- QA Run History (for regression tracking)
CREATE TABLE qa_runs (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id    UUID REFERENCES qa_projects(id) ON DELETE CASCADE,
  version       VARCHAR(50),
  run_date      TIMESTAMP DEFAULT NOW(),
  total_cases   INTEGER,
  passed        INTEGER,
  failed        INTEGER,
  blocked       INTEGER,
  skipped       INTEGER,
  pass_rate     DECIMAL(5,2),
  risk_level    VARCHAR(20),    -- low | medium | high | critical
  summary       TEXT            -- AI-generated run summary
);
```

---

## 5. FastAPI Endpoints

### QA Projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/qa/projects` | Create new QA project (with .md upload) |
| `GET` | `/qa/projects` | List all QA projects for sidebar |
| `GET` | `/qa/projects/{id}` | Get project overview + stats |
| `DELETE` | `/qa/projects/{id}` | Delete a QA project |

### Test Cases

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/qa/projects/{id}/cases` | Get all test cases (filter by category) |
| `GET` | `/qa/cases/{id}` | Get single test case detail |
| `PATCH` | `/qa/cases/{id}` | Update status, actual result, severity, notes |
| `POST` | `/qa/cases` | Manually add a test case |
| `DELETE` | `/qa/cases/{id}` | Delete a test case |

### Attachments

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/qa/cases/{id}/attachments` | Upload screenshot/video to a test case |
| `DELETE` | `/qa/attachments/{id}` | Remove an attachment |

### AI Processing

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/qa/analyze` | Send .md file to GPT-4 → returns all test cases |
| `POST` | `/qa/projects/{id}/ai-summary` | Trigger AI to analyze all results + write summary |

### Reports & Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/qa/projects/{id}/analytics` | Full stats: progress, pass rate, by category, failures |
| `GET` | `/qa/projects/{id}/report` | Generate final QA report |
| `GET` | `/qa/projects/{id}/report/pdf` | Export report as PDF |
| `GET` | `/qa/projects/{id}/report/docx` | Export report as Word doc |
| `GET` | `/qa/projects/{id}/report/md` | Export report as Markdown |

---

## 6. LLM Prompts — QA Agent

### PROMPT 1: Test Case Generator

Used when user uploads a `.md` file. Generates all test cases across all categories.

```
SYSTEM PROMPT — QA TEST CASE GENERATOR
═══════════════════════════════════════════════════════════════

You are a Senior QA Engineer and Test Architect with 10+ years
of experience in software quality assurance across web applications,
APIs, mobile apps, and enterprise software.

You will receive a document (requirements spec, BRD, feature spec,
or user stories) in markdown format. Your task is to:

1. EXTRACT any test cases that are explicitly or implicitly described
2. GENERATE comprehensive new test cases covering all testable scenarios
3. ORGANIZE all test cases into the 5 testing categories

For EACH test case, return a JSON object in this exact format:

{
  "tc_number": "TC-UI-001",
  "category": "ui",               // ui | api | e2e | performance | security
  "title": "Short descriptive title of the test",
  "description": "What this test verifies and why it matters",
  "priority": "high",             // critical | high | medium | low
  "preconditions": "What must be true before running this test",
  "test_steps": [
    { "step_number": 1, "action": "Navigate to /login page" },
    { "step_number": 2, "action": "Enter valid email in email field" },
    { "step_number": 3, "action": "Enter valid password" },
    { "step_number": 4, "action": "Click the Login button" }
  ],
  "expected_result": "User is redirected to /dashboard and sees their name",
  "ai_generated": true,
  "source": "generated"           // "generated" | "extracted"
}

CATEGORY GUIDELINES:

UI / Frontend Testing (category: "ui"):
  - Visual rendering of components
  - Form validation (client-side)
  - Responsive design breakpoints (mobile/tablet/desktop)
  - Navigation and routing
  - Loading and error states
  - Accessibility (ARIA labels, keyboard nav, color contrast)
  - Cross-browser behavior

API Testing (category: "api"):
  - Endpoint availability (200, 404, etc.)
  - Request/response payload validation
  - Authentication and authorization checks
  - Edge cases: empty body, missing fields, wrong types
  - Rate limiting
  - Error response formats

Workflow / E2E Testing (category: "e2e"):
  - Complete user journeys from login to task completion
  - Multi-step processes (e.g., signup → onboarding → first action)
  - Cross-feature interactions
  - Data persistence across screens
  - Session management

Performance Testing (category: "performance"):
  - Page load time under normal conditions
  - API response time benchmarks
  - Behavior under concurrent users
  - Large data set handling
  - Memory / CPU usage patterns
  - Image and asset optimization

Security Testing (category: "security"):
  - SQL injection attempts
  - XSS vulnerability checks
  - Unauthorized access to protected routes
  - Token expiry and refresh handling
  - Sensitive data exposure in responses
  - CORS policy verification
  - CSRF protection

RULES:
- Generate a MINIMUM of 5 test cases per category (25 total minimum)
- Prioritize based on business impact — mark login, payments, data
  operations as Critical or High
- Be specific in test steps — not "click button" but "click the
  blue 'Submit' button at the bottom of the form"
- Expected results must be measurable and unambiguous
- Flag edge cases with priority: "high" even if they seem unlikely

Return ONLY a valid JSON array of test case objects. No markdown, no explanation.

USER MESSAGE:
Here is the requirements/spec document to analyze:
[MD_FILE_CONTENT]
```

---

### PROMPT 2: AI Summary & Risk Analysis

Used after the PM has finished marking all test cases. Analyzes results and writes a full QA summary.

```
SYSTEM PROMPT — QA RESULTS ANALYZER
═══════════════════════════════════════════════════════════════

You are a Senior QA Lead preparing a final quality assessment
report for a software product based on a completed test run.

You will receive a JSON object containing all test cases with
their final statuses, severity ratings, and tester notes.

Your task is to produce a complete QA Analysis Summary with:

── EXECUTIVE SUMMARY ──
- 2-3 paragraph overall quality assessment
- Is the product READY TO RELEASE? (Yes / No / Conditional)
- One-sentence verdict: "The product is [safe/unsafe/conditionally ready]
  for release because [reason]."

── TEST RESULTS SUMMARY ──
- Total test cases: X
- Pass: X (X%)
- Fail: X (X%)
- Blocked: X | Skipped: X
- Overall pass rate: X%

── RISK ASSESSMENT ──
Overall Risk Level: CRITICAL / HIGH / MEDIUM / LOW
Reasoning: [Explain based on severity of failures]

Risk by Category:
  UI Testing:       [risk level] — [1 sentence reason]
  API Testing:      [risk level] — [1 sentence reason]
  E2E Testing:      [risk level] — [1 sentence reason]
  Performance:      [risk level] — [1 sentence reason]
  Security:         [risk level] — [1 sentence reason]

── CRITICAL FAILURES (Must Fix Before Release) ──
For each Critical/High severity failure:
  TC-XXX | [Title] | [Why this blocks release] | [Suggested fix]

── PATTERNS & ROOT CAUSES ──
Identify patterns in failures:
- Are failures concentrated in one area?
- Is there a likely root cause (e.g., "auth system appears unstable")?
- Are there cascading failures (one bug causes others)?

── RECOMMENDATIONS ──
Numbered list of actions, ordered by priority:
1. [Most urgent action]
2. [Second action]
...

── WHAT WAS TESTED WELL ──
Acknowledge areas with strong coverage and high pass rates.
Give the team credit where due.

── SUGGESTED NEXT STEPS ──
- What to fix first
- What to re-test after fixes
- What new test cases to add for uncovered areas
- Recommended timeline before next test cycle

Return your analysis as structured markdown.
Be direct and specific — avoid vague statements like "improve quality."

USER MESSAGE:
Project: [PROJECT_NAME]
Version: [VERSION]

Test Results JSON:
[TEST_CASES_WITH_RESULTS_JSON]
```

---

### PROMPT 3: Individual Test Case Suggestion

Used when the PM clicks "+ Add Manual Test" and wants AI to suggest a test case for a specific scenario.

```
SYSTEM PROMPT — SINGLE TEST CASE SUGGESTER
═══════════════════════════════════════════════════════════════

You are a QA engineer helping write a single, well-structured
test case based on a brief description from a tester.

The tester will give you a short description of what they want
to test. You will return ONE complete test case as a JSON object.

Use this exact format:
{
  "title": "...",
  "category": "ui|api|e2e|performance|security",
  "priority": "critical|high|medium|low",
  "description": "...",
  "preconditions": "...",
  "test_steps": [
    { "step_number": 1, "action": "..." }
  ],
  "expected_result": "..."
}

Rules:
- Infer the category from the description
- Be specific and actionable in test steps
- Return ONLY valid JSON, nothing else

USER MESSAGE:
I want to test: [TESTER_DESCRIPTION]
Product context: [PROJECT_DESCRIPTION]
```

---

## 7. Test Case Tracker — UI Logic

### State Machine for Each Test Case

```
         ┌─────────────┐
         │   PENDING   │ ← Default state when generated
         └──────┬──────┘
                │ Tester opens test case
                ▼
         ┌─────────────┐
         │ IN PROGRESS │
         └──────┬──────┘
                │
        ┌───────┼───────────────┐
        ▼       ▼               ▼
   ┌──────┐ ┌──────┐      ┌─────────┐
   │ PASS │ │ FAIL │      │ BLOCKED │
   └──────┘ └──┬───┘      └─────────┘
               │
               ▼
        [Severity Picker]
        [Actual Result field]
        [Screenshot Upload]
```

### Frontend State Logic (TypeScript)

```typescript
// lib/types.ts
export type TestStatus = 'pending' | 'in_progress' | 'pass' | 'fail' | 'blocked' | 'skipped'
export type Severity = 'critical' | 'high' | 'medium' | 'low'
export type Priority = 'critical' | 'high' | 'medium' | 'low'
export type TestCategory = 'ui' | 'api' | 'e2e' | 'performance' | 'security'

export interface TestCase {
  id: string
  project_id: string
  tc_number: string
  category: TestCategory
  title: string
  description: string
  preconditions: string
  test_steps: { step_number: number; action: string }[]
  expected_result: string
  actual_result?: string
  status: TestStatus
  severity?: Severity
  priority: Priority
  tester_notes?: string
  attachments?: Attachment[]
  ai_generated: boolean
  created_at: string
  updated_at: string
}

export interface Attachment {
  id: string
  filename: string
  file_url: string
  file_type: string
  caption?: string
}

export interface QAProject {
  id: string
  name: string
  version: string
  status: 'draft' | 'in_progress' | 'complete'
  total_cases: number
  passed: number
  failed: number
  blocked: number
  skipped: number
  pending: number
  pass_rate: number
}
```

### Test Case Update Handler

```typescript
// components/TestCaseDetail.tsx (key logic)

const handleStatusChange = async (newStatus: TestStatus) => {
  // If marking as fail, require severity before saving
  if (newStatus === 'fail' && !severity) {
    setShowSeverityPicker(true)
    return
  }

  await api.patch(`/qa/cases/${testCase.id}`, {
    status: newStatus,
    actual_result: actualResult,
    severity: newStatus === 'fail' ? severity : null,
    tester_notes: testerNotes,
  })

  // Auto-advance to next pending test case in same category
  const nextPending = testCases.find(
    tc => tc.category === testCase.category &&
          tc.status === 'pending' &&
          tc.id !== testCase.id
  )

  if (nextPending) {
    router.push(`/qa/${projectId}/${testCase.category}?open=${nextPending.id}`)
  }

  // Check if ALL cases in project are done
  const allDone = testCases.every(tc =>
    ['pass', 'fail', 'blocked', 'skipped'].includes(tc.status)
  )
  if (allDone) {
    triggerAISummary()  // Auto-trigger AI analysis when complete
    router.push(`/qa/${projectId}?completed=true`)
  }
}
```

---

## 8. Photo Upload & Error Attachment

### Upload Strategy

```
Per test case:
- Max 10 attachments
- Accepted formats: PNG, JPG, JPEG, WebP, MP4 (short clips)
- Max file size: 10MB per file
- Storage: AWS S3 or Supabase Storage bucket

Attachments are ONLY available on failed/blocked test cases
(grayed out and disabled for passing tests)
```

### Backend Upload Endpoint

```python
# routers/qa.py
from fastapi import UploadFile, File, HTTPException
import boto3, uuid

s3 = boto3.client('s3')

@router.post("/qa/cases/{case_id}/attachments")
async def upload_attachment(
    case_id: str,
    file: UploadFile = File(...),
    caption: str = None
):
    # Validate test case exists and has failed status
    test_case = await db.get_test_case(case_id)
    if test_case['status'] not in ['fail', 'blocked', 'in_progress']:
        raise HTTPException(400, "Attachments only for failed/blocked/in-progress cases")

    # Validate file type
    allowed = ['image/png', 'image/jpeg', 'image/webp', 'video/mp4']
    if file.content_type not in allowed:
        raise HTTPException(400, f"File type {file.content_type} not allowed")

    # Upload to S3
    key = f"qa-attachments/{case_id}/{uuid.uuid4()}_{file.filename}"
    s3.upload_fileobj(file.file, 'your-bucket', key)
    file_url = f"https://your-bucket.s3.amazonaws.com/{key}"

    # Save to DB
    attachment = await db.create_attachment({
        'test_case_id': case_id,
        'filename': file.filename,
        'file_url': file_url,
        'file_type': file.content_type,
        'caption': caption
    })

    return attachment
```

### Screenshot Display in Report

When generating the final report, screenshots are embedded:
- **PDF:** Images rendered inline below the failed test case
- **Markdown:** Images referenced as `![caption](url)`
- **DOCX:** Images embedded as inline figures with captions

---

## 9. Analytics & Progress Dashboard

### Analytics Endpoint Response Shape

```json
{
  "project_id": "uuid",
  "project_name": "Project Alpha",
  "version": "v1.2",
  "overall": {
    "total": 72,
    "passed": 48,
    "failed": 14,
    "blocked": 5,
    "skipped": 3,
    "pending": 2,
    "pass_rate": 77.4,
    "completion_rate": 97.2,
    "risk_level": "high"
  },
  "by_category": {
    "ui":          { "total": 18, "passed": 15, "failed": 2, "blocked": 1, "pass_rate": 88.2 },
    "api":         { "total": 16, "passed": 9,  "failed": 5, "blocked": 2, "pass_rate": 64.3 },
    "e2e":         { "total": 14, "passed": 11, "failed": 3, "blocked": 0, "pass_rate": 78.6 },
    "performance": { "total": 12, "passed": 8,  "failed": 2, "blocked": 2, "pass_rate": 80.0 },
    "security":    { "total": 12, "passed": 5,  "failed": 2, "blocked": 0, "pass_rate": 71.4 }
  },
  "by_severity": {
    "critical": 3,
    "high": 6,
    "medium": 4,
    "low": 1
  },
  "critical_failures": [
    { "tc_number": "TC-API-007", "title": "Auth token not invalidated on logout", "severity": "critical" },
    { "tc_number": "TC-UI-012",  "title": "Login button unresponsive on mobile", "severity": "critical" }
  ],
  "completion_history": [
    { "date": "2025-02-20", "completed": 12 },
    { "date": "2025-02-21", "completed": 29 },
    { "date": "2025-02-22", "completed": 48 },
    { "date": "2025-02-25", "completed": 70 }
  ]
}
```

### Charts to Render (Frontend)

```
1. DONUT CHART — Overall Results
   Segments: Pass (green) / Fail (red) / Blocked (orange) / Skipped (gray) / Pending (light gray)

2. BAR CHART — Results by Category
   5 grouped bars, each showing Pass/Fail/Blocked per category

3. SEVERITY PIE CHART — Failed Tests by Severity
   Critical (red) / High (orange) / Medium (yellow) / Low (green)

4. LINE CHART — Daily Progress
   X axis: dates, Y axis: cumulative completed tests
   Shows testing velocity over time

5. HORIZONTAL PROGRESS BARS — Per Category Completion
   One bar per category showing % complete
```

### "Work Completed" Celebration Screen

When all test cases are marked (none in `pending` state), trigger:

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│              🎉 Testing Complete!                           │
│                                                             │
│         Project Alpha v1.2 — Full QA Run Done              │
│                                                             │
│         Pass Rate:     77.4%                                │
│         Risk Level:    🟠 HIGH                              │
│         Duration:      5 days                               │
│                                                             │
│         AI is analyzing your results...  ████████░░  80%   │
│                                                             │
│  [View Analytics Dashboard]    [Generate QA Report]         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 10. Final QA Report Generator

### Report Structure (All Formats)

The final QA Report is auto-generated and divided into these exact sections:

```
QA TESTING REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Project:       Project Alpha
Version:       v1.2
Test Period:   Feb 20 – Feb 25, 2025
Prepared by:   AI QA Dashboard
Risk Level:    🟠 HIGH

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SECTION 1: EXECUTIVE SUMMARY
  AI-generated overall assessment paragraph
  Release Verdict: ⛔ NOT READY — Critical issues must be resolved

SECTION 2: TEST RESULTS OVERVIEW
  Summary table + donut chart (embedded in PDF/DOCX)

SECTION 3: UI / FRONTEND TESTING
  3.1 Summary (pass rate, key findings)
  3.2 All test cases with status
  3.3 Failed test cases with screenshots + severity

SECTION 4: API TESTING
  4.1 Summary
  4.2 All test cases
  4.3 Failed cases with details

SECTION 5: WORKFLOW / E2E TESTING
  5.1 Summary
  5.2 All test cases
  5.3 Failed cases

SECTION 6: PERFORMANCE TESTING
  6.1 Summary
  6.2 All test cases
  6.3 Failed cases

SECTION 7: SECURITY TESTING
  7.1 Summary
  7.2 All test cases
  7.3 Failed cases with risk assessment

SECTION 8: CRITICAL & HIGH SEVERITY FAILURES
  Consolidated list of all Critical + High failures
  Each with: description, steps to reproduce, screenshots, suggested fix

SECTION 9: RISK ASSESSMENT
  Per-category risk levels
  Overall risk matrix

SECTION 10: AI ANALYSIS & RECOMMENDATIONS
  Root cause patterns
  Priority fix list
  Suggested regression test cases
  Release recommendation

SECTION 11: APPENDIX
  A. Full test case list with IDs and statuses
  B. All screenshots and attachments
  C. Test environment details
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Export Backend Logic

```python
# services/qa_report_generator.py
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image
import markdown2
from docx import Document as DocxDocument

async def generate_qa_report(project_id: str, format: str) -> bytes:
    # 1. Fetch all data
    project = await db.get_qa_project(project_id)
    test_cases = await db.get_all_test_cases(project_id)
    attachments = await db.get_all_attachments(project_id)
    ai_summary = await db.get_ai_summary(project_id)

    # 2. Structure data by category
    by_category = {
        'ui': [], 'api': [], 'e2e': [],
        'performance': [], 'security': []
    }
    for tc in test_cases:
        by_category[tc['category']].append(tc)

    # 3. Generate based on format
    if format == 'md':
        return generate_markdown_report(project, by_category, ai_summary)
    elif format == 'pdf':
        return generate_pdf_report(project, by_category, ai_summary, attachments)
    elif format == 'docx':
        return generate_docx_report(project, by_category, ai_summary, attachments)
```

---

## 11. Component Breakdown

### New Components to Build

```
components/qa/
├── QASidebarSection.tsx       # Sidebar QA section with project list + "+ Analyze More" button
├── NewQAModal.tsx             # Upload .md file modal with settings
├── QAProjectCard.tsx          # Card showing project name, pass rate, status badge
├── QAProjectDashboard.tsx     # Main overview: stats + category progress bars
├── TestCaseTable.tsx          # Filterable/sortable table of test cases per category
├── TestCaseDetail.tsx         # Full test case view with all fields + action buttons
├── StatusBadge.tsx            # Colored badge for Pass/Fail/Blocked/etc.
├── SeverityPicker.tsx         # Radio buttons for Critical/High/Medium/Low
├── ScreenshotUploader.tsx     # Drag-drop upload zone with preview thumbnails
├── QAAnalyticsCharts.tsx      # All chart components (donut, bar, line, pie)
├── CompletionCelebration.tsx  # Full-screen "Testing Complete" overlay
├── QAReportViewer.tsx         # Read-only formatted report with export buttons
└── ExportPanel.tsx            # Export as PDF / DOCX / Markdown buttons
```

---

## 12. Complete Folder Structure

```
frontend/
└── app/
    └── qa/
        ├── page.tsx                         # QA home — list of all QA projects
        ├── new/
        │   └── page.tsx                     # New QA analysis setup page
        └── [project_id]/
            ├── page.tsx                     # Project dashboard + analytics
            ├── ui-testing/
            │   └── page.tsx                 # UI test cases tracker
            ├── api-testing/
            │   └── page.tsx                 # API test cases tracker
            ├── e2e-testing/
            │   └── page.tsx                 # E2E test cases tracker
            ├── performance/
            │   └── page.tsx                 # Performance test cases tracker
            ├── security/
            │   └── page.tsx                 # Security test cases tracker
            └── report/
                └── page.tsx                 # Final report + export panel

backend/
└── routers/
    └── qa.py                                # All QA endpoints
└── services/
    ├── qa_agent.py                          # GPT-4 integration for test generation
    ├── qa_report_generator.py               # PDF/DOCX/MD report generation
    └── qa_analytics.py                      # Stats aggregation queries
└── models/
    ├── qa_project.py
    ├── test_case.py
    ├── tc_attachment.py
    └── qa_run.py
```

---

## 🧠 Things You Might Have Missed (Recommended Additions)

The following features would make this tool significantly more powerful for a QA workflow and are worth considering:

| Feature | Value | Effort |
|---------|-------|--------|
| **Regression History** | Compare pass rates across versions (v1.0 vs v1.1 vs v1.2) | Medium |
| **Test Case Reordering** | Drag-and-drop to prioritize which tests to run first | Low |
| **Quick Filter: Only Failures** | One-click to see only failed test cases | Low |
| **Bulk Status Update** | Select multiple test cases and mark all as skipped/blocked | Low |
| **Keyboard Shortcuts** | Press P = Pass, F = Fail, B = Blocked while in test case | Low |
| **Test Case Comments** | Threaded notes on a test case (useful for blocker context) | Medium |
| **Environment Tags** | Tag tests as tested-on: Chrome / Safari / Mobile / Staging | Low |
| **Defect ID Linking** | Link a failed test to a Jira ticket ID (future integration) | Low |
| **AI Re-Analysis Button** | After fixing bugs, re-analyze which tests to re-run | Medium |
| **Time Tracking** | Log how long each test case took (useful for estimation) | Medium |
| **Coverage Heatmap** | Visual map showing which features have most test coverage | High |
| **Shareable Report Link** | Public read-only URL to share QA report with client/team | Medium |

---

*QA Analysis Report Module — AI Dashboard Extension*
*Stack: Next.js 14 + FastAPI + GPT-4o*
