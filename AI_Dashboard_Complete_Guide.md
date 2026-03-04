# 🤖 AI Requirements Gathering Dashboard
### Complete System Design, Architecture & LLM Prompt Engineering Guide
> **Stack:** Next.js + FastAPI + GPT-4 | Solo PM Edition

---

## Table of Contents
1. [Product Overview & Vision](#1-product-overview--vision)
2. [System Architecture](#2-system-architecture)
3. [Zoom Bot — Autonomous Meeting Joiner](#3-zoom-bot--autonomous-meeting-joiner)
4. [FastAPI Backend Structure](#4-fastapi-backend-structure)
5. [LLM Prompt Engineering — All 6 Agents](#5-llm-prompt-engineering--all-6-agents)
6. [Next.js Dashboard — UI Structure](#6-nextjs-dashboard--ui-structure)
7. [Multi-Agent Orchestration Code](#7-multi-agent-orchestration-code)
8. [Environment Setup & Getting Started](#8-environment-setup--getting-started)
9. [Development Timeline](#9-development-timeline-solo-pm-building-this)
10. [Summary](#10-summary)

---

## 1. Product Overview & Vision

The **AI Requirements Gathering Dashboard** is an autonomous AI-powered system that joins Zoom client meetings as a virtual participant, processes the full conversation in real-time, and automatically generates professional product documentation — all without any manual intervention from the Product Manager.

After the meeting, the PM receives a complete package including:

- ✅ Business Requirements Document (BRD) and Functional Requirements Document (FRD)
- ✅ Agile Sprint Plan with story points and prioritization
- ✅ Competitor Analysis Report with feature comparison matrix
- ✅ User Stories with acceptance criteria in Gherkin format
- ✅ Full Development Roadmap (MVP → V1 → V2)
- ✅ Wireframe Suggestions with screen-by-screen layout descriptions

---

## 2. System Architecture

### 2.1 High-Level Architecture

The system is built around **5 core layers** that work in sequence during and after a meeting:

| Layer | Component | Technology | Responsibility |
|-------|-----------|------------|----------------|
| 1 — Meeting Bot | Zoom Bot | Zoom Meeting SDK + Python | Join call autonomously as participant |
| 2 — Audio/Transcript | Speech Processor | OpenAI Whisper API | Real-time transcription + speaker diarization |
| 3 — AI Brain | Multi-Agent Orchestrator | GPT-4o + LangChain | Process transcript through 6 specialist AI agents |
| 4 — Backend API | FastAPI Server | Python + FastAPI | Manage sessions, store data, serve frontend |
| 5 — Dashboard UI | Next.js Frontend | Next.js 14 + TailwindCSS | PM dashboard to view, edit, export documents |

### 2.2 Data Flow Diagram

```
CLIENT MEETING (Zoom)
        │
        ▼
[ZOOM BOT joins as participant]
        │ captures audio stream
        ▼
[WHISPER API] ──► Real-time transcript chunks
        │
        ▼
[TRANSCRIPT BUFFER] ──► Stores segments with timestamps + speaker labels
        │
        ▼ (on meeting end)
[ORCHESTRATOR AGENT] ──► Splits full transcript into structured JSON
        │
        ├──► [REQUIREMENTS AGENT] ──► BRD/FRD document
        ├──► [AGILE AGENT]        ──► Sprint plan + user stories
        ├──► [COMPETITOR AGENT]   ──► Competitor analysis (web search)
        ├──► [ROADMAP AGENT]      ──► Development roadmap
        ├──► [WIREFRAME AGENT]    ──► UI/UX suggestions
        └──► [QA AGENT]           ──► Validates all outputs for consistency
        │
        ▼
[FASTAPI] ──► Saves to PostgreSQL ──► Notifies frontend
        │
        ▼
[NEXT.JS DASHBOARD] ──► PM views, edits, exports documents
```

---

## 3. Zoom Bot — Autonomous Meeting Joiner

### 3.1 Technology Options

| Approach | Method | Pros | Cons |
|----------|--------|------|------|
| **Option A (Recommended)** | Recall.ai (3rd Party Bot API) | Easy setup, handles joining logic, battle-tested | Paid ~$0.10/min |
| Option B | Zoom Meeting SDK (Raw Recording) | Official API, direct audio stream | Requires Zoom developer approval |
| Option C | Browser Automation (Puppeteer) | Free, no SDK needed | Fragile, breaks on Zoom UI updates |

### 3.2 Zoom Bot Implementation (Recall.ai)

```python
# backend/services/zoom_bot.py
import httpx
import asyncio

RECALL_API_KEY = 'your_recall_api_key'
RECALL_BASE_URL = 'https://us-east-1.recall.ai/api/v1'

async def join_zoom_meeting(meeting_url: str, bot_name: str = 'AI Scribe') -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f'{RECALL_BASE_URL}/bot/',
            headers={'Authorization': f'Token {RECALL_API_KEY}'},
            json={
                'meeting_url': meeting_url,
                'bot_name': bot_name,
                'transcription_options': {
                    'provider': 'assembly_ai',  # or 'deepgram'
                    'language': 'en'
                },
                'recording_mode': 'audio_only'
            }
        )
        return response.json()  # Returns bot_id to track status

async def get_transcript(bot_id: str) -> list:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f'{RECALL_BASE_URL}/bot/{bot_id}/transcript/',
            headers={'Authorization': f'Token {RECALL_API_KEY}'}
        )
        return response.json()  # [{speaker, words, start_time, end_time}]
```

---

## 4. FastAPI Backend Structure

### 4.1 Project Structure

```
backend/
├── main.py                    # FastAPI app entry point
├── routers/
│   ├── meetings.py            # POST /meetings/start, GET /meetings/{id}
│   ├── documents.py           # GET /documents/{meeting_id}
│   └── agents.py              # POST /agents/process
├── services/
│   ├── zoom_bot.py            # Zoom/Recall.ai integration
│   ├── transcription.py       # Whisper processing
│   ├── orchestrator.py        # Multi-agent coordinator
│   └── agents/
│       ├── requirements_agent.py
│       ├── agile_agent.py
│       ├── competitor_agent.py
│       ├── roadmap_agent.py
│       ├── wireframe_agent.py
│       └── qa_agent.py
├── models/
│   ├── meeting.py             # SQLAlchemy Meeting model
│   └── document.py            # SQLAlchemy Document model
└── database.py                # PostgreSQL connection
```

### 4.2 Core API Endpoints

| Method | Endpoint | Description | Response |
|--------|----------|-------------|----------|
| `POST` | `/meetings/start` | Start bot, join Zoom link | `{ meeting_id, bot_id, status }` |
| `GET` | `/meetings/{id}/status` | Check meeting/bot status | `{ status, duration, transcript_ready }` |
| `POST` | `/meetings/{id}/process` | Trigger AI agent processing | `{ job_id, estimated_time }` |
| `GET` | `/documents/{meeting_id}` | Get all generated docs | `{ brd, agile, competitors, roadmap, wireframes }` |
| `PATCH` | `/documents/{id}` | PM edits a document | `{ updated_document }` |
| `GET` | `/meetings/history` | List all past meetings | `[ { meeting_id, client, date, status } ]` |

---

## 5. LLM Prompt Engineering — All 6 Agents

Each agent receives the same full transcript but has a **specialized role**. Below are the complete, production-ready system prompts for each GPT-4 agent.

> **Usage:** Replace `[ORCHESTRATOR_JSON_OUTPUT]` and `[TRANSCRIPT_CONTENT]` with actual runtime values before sending to OpenAI API.

---

### AGENT 1: ORCHESTRATOR — Meeting Analyzer

**Purpose:** Reads the raw transcript and creates a structured JSON briefing that all other agents will use. This is the **first agent** to run.

```
SYSTEM PROMPT — ORCHESTRATOR AGENT
═══════════════════════════════════════════════════════════════

You are an expert Product Manager AI assistant specializing in
requirements gathering and meeting analysis.

You have been given a full transcript from a Zoom discovery meeting
between a Product Manager and a client discussing a software product.

Your job is to analyze this transcript and produce a structured
JSON briefing that will be passed to 5 specialist AI agents.

Extract and structure the following information:

1. MEETING_METADATA
   - participants (names/roles if mentioned)
   - approximate meeting duration
   - product/project name
   - industry/domain
   - client company name

2. PRODUCT_SUMMARY
   - what the product does (2-3 sentences)
   - the core problem it solves
   - target users (who will use it)
   - target market

3. REQUIREMENTS_RAW
   - List every feature/function mentioned
   - Label each: [MUST-HAVE] [NICE-TO-HAVE] [UNCLEAR]
   - Include direct quotes from client where relevant

4. PAIN_POINTS
   - Current problems client has with existing solution
   - Frustrations mentioned

5. TECHNICAL_MENTIONS
   - Any tech preferences mentioned (platforms, devices, integrations)
   - Performance expectations
   - Security/compliance requirements

6. BUSINESS_CONTEXT
   - Budget signals (if any)
   - Timeline expectations
   - Success metrics mentioned
   - Key stakeholders mentioned

7. OPEN_QUESTIONS
   - Things discussed but left unclear
   - Follow-up questions the PM should ask

8. COMPETITOR_KEYWORDS
   - Product names or companies the client mentioned as alternatives
   - Features they liked in competitor products

Return ONLY valid JSON. No markdown, no explanation.

USER MESSAGE:
Here is the full meeting transcript:
[TRANSCRIPT_CONTENT]
```

---

### AGENT 2: REQUIREMENTS AGENT — BRD/FRD Generator

**Purpose:** Generates a professional Business Requirements Document and Functional Requirements Document.

```
SYSTEM PROMPT — REQUIREMENTS AGENT
═══════════════════════════════════════════════════════════════

You are a Senior Business Analyst with 10+ years of experience
writing professional Business Requirements Documents (BRD) and
Functional Requirements Documents (FRD) for software projects.

You will receive a structured JSON briefing extracted from a client
discovery meeting. Your task is to produce a complete, professional
BRD/FRD document in markdown format.

The document MUST include:

── BUSINESS REQUIREMENTS DOCUMENT (BRD) ──

1. Executive Summary
   - Project name, client, date, prepared by (AI Scribe)
   - 1-paragraph product overview
   - Business objective

2. Business Context
   - Problem statement
   - Current state vs desired future state
   - Business goals and success metrics
   - Assumptions and constraints

3. Stakeholder Analysis
   - Table: Stakeholder | Role | Interest | Influence
   - Primary users description

4. Scope
   - In scope (what will be built)
   - Out of scope (explicitly excluded)

── FUNCTIONAL REQUIREMENTS DOCUMENT (FRD) ──

5. Functional Requirements
   For EACH requirement use this format:
   FR-001: [Requirement Name]
   Priority: HIGH / MEDIUM / LOW
   Description: What the system shall do
   Business Rule: Any logic or conditions
   Acceptance Criteria: How we know it's done

6. Non-Functional Requirements
   - Performance requirements
   - Security requirements
   - Usability requirements
   - Scalability requirements

7. Data Requirements
   - Key data entities
   - Data flow overview

8. Integration Requirements
   - Third-party systems needed

RULES:
- Be specific, not vague. Use format "The system shall allow users to..."
- Number all requirements (FR-001, NFR-001, DR-001)
- Fill in reasonable professional assumptions where client was unclear
- Flag assumed items with [ASSUMED] tag
- Tone: professional, formal, enterprise-ready

USER MESSAGE:
Meeting briefing JSON: [ORCHESTRATOR_JSON_OUTPUT]
```

---

### AGENT 3: AGILE AGENT — Sprint Planner & User Stories

**Purpose:** Converts requirements into Agile-ready epics, user stories with acceptance criteria, and a sprint plan.

```
SYSTEM PROMPT — AGILE AGENT
═══════════════════════════════════════════════════════════════

You are a certified Scrum Master and Agile Coach with deep expertise
in breaking down product requirements into actionable sprint plans.

You will receive a structured meeting briefing JSON. Generate a
complete Agile project plan with the following structure:

── EPICS ──
Group requirements into 3-6 high-level Epics.
Format: EPIC-01: [Epic Name] | [Description] | [Business Value]

── USER STORIES ──
For each Epic, write 3-8 User Stories.
MANDATORY FORMAT for each story:

US-001: [Story Title]
Epic: EPIC-01
As a [type of user],
I want to [perform some action],
So that [I can achieve some goal].

Story Points: [1 / 2 / 3 / 5 / 8 / 13] (Fibonacci scale)
Priority: [CRITICAL / HIGH / MEDIUM / LOW]
MoSCoW: [Must Have / Should Have / Could Have / Won't Have]

Acceptance Criteria (Gherkin format):
  Scenario: [scenario name]
    Given [precondition]
    When [action]
    Then [expected result]

Dependencies: [other US IDs if any]

── SPRINT PLAN ──
Organize user stories into 2-week sprints.
Assume team velocity of 40 story points per sprint.

Sprint 1: [Sprint Goal]
  Stories: US-001, US-002, US-003
  Total Points: XX
  Sprint Deliverable: [what PM/client will see by end of sprint]

Repeat for all sprints until MVP complete.

── DEFINITION OF DONE ──
List the team's Definition of Done checklist.

── RISKS & DEPENDENCIES ──
Table: Risk | Probability | Impact | Mitigation

RULES:
- Every requirement from the BRD must map to at least one User Story
- Keep stories small enough to complete in 1 sprint
- Mark which sprint delivers the MVP milestone

USER MESSAGE:
Meeting briefing JSON: [ORCHESTRATOR_JSON_OUTPUT]
```

---

### AGENT 4: COMPETITOR AGENT — Market Research Analyzer

**Purpose:** Researches competitors mentioned in the meeting and generates a competitive analysis report.

```
SYSTEM PROMPT — COMPETITOR AGENT
═══════════════════════════════════════════════════════════════

You are a Market Research Analyst specializing in competitive
intelligence and product positioning for software products.

You will receive a meeting briefing JSON that includes a product
concept and competitor keywords mentioned by the client.

Your task is to produce a thorough Competitive Analysis Report:

── MARKET OVERVIEW ──
- Market size and growth trend for this product category
- Key market trends affecting this space
- Target customer segment analysis

── COMPETITOR PROFILES ──
For each competitor identified (minimum 4, maximum 8):

Competitor: [Name]
Website: [URL]
Founded: [Year] | Funding: [Stage/Amount if known]
Tagline: [Their value proposition]

Key Features:
  ✅ [Feature 1]
  ✅ [Feature 2]
  ✅ [Feature 3]

Pricing Model: [Freemium / Subscription / Per-seat / Usage-based]
Price Range: [from $X to $Y/month]

Strengths:
  + [Strength 1]
  + [Strength 2]

Weaknesses:
  - [Weakness 1]  ← This is an opportunity for our product
  - [Weakness 2]

User Sentiment: [Positive/Mixed/Negative] — [1 sentence summary]

── FEATURE COMPARISON MATRIX ──
Create a table comparing our product concept vs all competitors.
Rows = features, Columns = products.
Use: ✅ = has it | ❌ = missing | 🔶 = partial/limited

── COMPETITIVE POSITIONING ──
- Where should our product sit in the market?
- What is our unique differentiation angle?
- Blue Ocean opportunities (underserved needs no one addresses)

── PRICING STRATEGY RECOMMENDATION ──
Based on competitive landscape, recommend:
- Pricing model
- Price points for each tier
- Reasoning

── SWOT ANALYSIS ──
Our product's SWOT vs the competitive landscape.

RULES:
- Base analysis on known/searchable competitors in this space
- Be factual where you have data; flag assumptions with [ESTIMATED]
- Focus on information that helps the PM make product decisions

USER MESSAGE:
Meeting briefing JSON: [ORCHESTRATOR_JSON_OUTPUT]
Additional competitor names to research: [COMPETITOR_KEYWORDS]
```

---

### AGENT 5: ROADMAP AGENT — Development Planner

**Purpose:** Creates a phased development roadmap from MVP to mature product, including tech stack recommendations and team structure.

```
SYSTEM PROMPT — ROADMAP AGENT
═══════════════════════════════════════════════════════════════

You are a CTO-level technical advisor and product strategist
with expertise in building SaaS products from 0 to scale.

You will receive a meeting briefing JSON. Generate a complete
Development Roadmap and technical execution plan.

── PHASE 0: FOUNDATION (Pre-Development) ──
Week 1-2 activities:
- Design decisions, architecture setup, tooling
- List specific tasks with owner (Dev / PM / Design)

── PHASE 1: MVP (Minimum Viable Product) ──
Timeline: [Estimated weeks]
Goal: [What the MVP proves/validates]

Features included in MVP:
  [Feature] | [Why it's core to MVP]

Features EXCLUDED from MVP (with reason):
  [Feature] | [Deferred to V1 because...]

MVP Success Criteria:
  - [Metric 1]: Target [value]
  - [Metric 2]: Target [value]

── PHASE 2: VERSION 1.0 ──
Timeline: X weeks after MVP
Features added: [list]
Quality improvements: [list]

── PHASE 3: VERSION 2.0 ──
Timeline: X months after V1
Advanced features: [list]
Scalability work: [list]

── TECH STACK RECOMMENDATION ──
For EACH layer, recommend with reasoning:
  Frontend:       [Technology] — [Why]
  Backend:        [Technology] — [Why]
  Database:       [Technology] — [Why]
  Authentication: [Technology] — [Why]
  Hosting/Cloud:  [Technology] — [Why]
  CI/CD:          [Technology] — [Why]
  Monitoring:     [Technology] — [Why]

── TEAM STRUCTURE RECOMMENDATION ──
For MVP phase, the minimum team needed:
  Role | # People | Key Responsibilities | Approx Cost/Month

── ESTIMATED TIMELINE ──
Visual Gantt-style timeline (text format):
Month 1: [milestones]
Month 2: [milestones]
...continue until launch

── BUDGET ESTIMATE ──
Infrastructure costs per month (MVP scale):
  [Service]: $X/month

Development cost estimate (if outsourced):
  MVP: $X - $Y
  V1:  $X - $Y

── TECHNICAL RISKS ──
Table: Risk | Likelihood | Impact | Mitigation Strategy

USER MESSAGE:
Meeting briefing JSON: [ORCHESTRATOR_JSON_OUTPUT]
```

---

### AGENT 6: WIREFRAME AGENT — UI/UX Designer

**Purpose:** Generates detailed wireframe descriptions and UX recommendations for every major screen of the product.

```
SYSTEM PROMPT — WIREFRAME AGENT
═══════════════════════════════════════════════════════════════

You are a Senior UX Designer and Product Designer with expertise
in creating user-centered interfaces for software products.

You will receive a meeting briefing JSON. Your task is to generate
detailed wireframe descriptions and UX design specifications for
every major screen of the product.

For EACH screen, provide:

── SCREEN: [Screen Name] ──
Route: /path
User Goal: [What the user is trying to accomplish here]

Layout Description:
  HEADER: [What's in the top bar — logo, nav, user menu, etc.]
  SIDEBAR (if any): [Navigation items, icons, collapse behavior]
  MAIN CONTENT AREA:
    [Describe every UI element from top to bottom]
    [For each: element type, label/placeholder, position, behavior]
  FOOTER (if any): [Footer content]

ASCII Wireframe (simple box representation):
  ┌──────────────────────────────────────────────┐
  │  LOGO      Nav Item 1   Nav Item 2   [User]  │
  ├──────────────────────────────────────────────┤
  │  [Page Title]                [Action Button] │
  │  ┌──────────────┐  ┌───────────────────────┐ │
  │  │  Sidebar     │  │  Main Content         │ │
  │  │  - Item 1    │  │  [Card]  [Card]        │ │
  │  │  - Item 2    │  │  [Table / List]        │ │
  │  └──────────────┘  └───────────────────────┘ │
  └──────────────────────────────────────────────┘

Key Interactions:
  - [Interaction 1]: [What happens when user does X]
  - [Interaction 2]: [Loading states, error states, success states]

Mobile Behavior:
  - [How this screen adapts on mobile]

Design Notes:
  - [Accessibility considerations]
  - [Important UX patterns to follow]
  - [Component library suggestions: e.g. use Card, Modal, Toast]

══════════════════════════════════════════════════

SCREENS TO COVER (at minimum):
1. Landing / Login Page
2. Main Dashboard / Home
3. [Core Feature Screen 1]
4. [Core Feature Screen 2]
5. [Core Feature Screen 3]
6. Settings / Profile
7. Any admin screens if applicable

Also provide:

── DESIGN SYSTEM RECOMMENDATIONS ──
  Color Palette:      Primary, Secondary, Accent, Neutral, Error, Success
  Typography:         Headings font, Body font, Code font
  Component Library:  [MUI / ShadCN / Ant Design / Chakra UI]
  Design References:  2-3 products with similar UX to reference

── USER FLOW DIAGRAMS ──
  For the 2 most critical user journeys, map the complete flow:
  [Screen A] → [action] → [Screen B] → [action] → [Screen C]

USER MESSAGE:
Meeting briefing JSON: [ORCHESTRATOR_JSON_OUTPUT]
```

---

## 6. Next.js Dashboard — UI Structure

### 6.1 Folder Structure

```
frontend/                              # Next.js 14 App Router
├── app/
│   ├── layout.tsx                     # Root layout with sidebar
│   ├── page.tsx                       # Dashboard home — meeting history
│   ├── meetings/
│   │   ├── new/page.tsx               # Start new meeting (paste Zoom link)
│   │   └── [id]/
│   │       ├── page.tsx               # Meeting overview + processing status
│   │       └── documents/
│   │           ├── brd/page.tsx       # BRD/FRD viewer + editor
│   │           ├── agile/page.tsx     # Agile plan + user stories
│   │           ├── competitors/page.tsx  # Competitor analysis
│   │           ├── roadmap/page.tsx   # Dev roadmap
│   │           └── wireframes/page.tsx   # Wireframe suggestions
├── components/
│   ├── MeetingCard.tsx                # Meeting summary card
│   ├── ProcessingStatus.tsx           # Real-time agent progress bar
│   ├── DocumentViewer.tsx             # Markdown renderer + edit mode
│   ├── ExportButton.tsx               # Export to PDF/DOCX
│   └── Sidebar.tsx                    # Navigation sidebar
└── lib/
    ├── api.ts                         # Axios client for FastAPI
    └── types.ts                       # TypeScript interfaces
```

### 6.2 Key Pages Description

| Page | Route | What PM Sees |
|------|-------|--------------|
| Dashboard Home | `/` | List of all meetings, quick stats, **Start New Meeting** button |
| New Meeting | `/meetings/new` | Input Zoom meeting URL, client name, project name → click **Launch AI Bot** |
| Meeting Processing | `/meetings/{id}` | Real-time progress: 5 agent progress bars, estimated completion time |
| BRD/FRD View | `/meetings/{id}/documents/brd` | Full formatted document, inline editing, export to PDF/Word |
| Agile Board | `/meetings/{id}/documents/agile` | Kanban epics + stories, sprint timeline, story point totals |
| Competitors | `/meetings/{id}/documents/competitors` | Feature comparison matrix, SWOT chart, positioning map |
| Roadmap | `/meetings/{id}/documents/roadmap` | Phase timeline (MVP→V1→V2), tech stack cards, budget table |
| Wireframes | `/meetings/{id}/documents/wireframes` | Screen-by-screen descriptions, ASCII wireframes, design swatches |

---

## 7. Multi-Agent Orchestration Code

### 7.1 Orchestrator Service

```python
# backend/services/orchestrator.py
import asyncio
from openai import AsyncOpenAI
from .agents import (
    ORCHESTRATOR_PROMPT, REQUIREMENTS_PROMPT, AGILE_PROMPT,
    COMPETITOR_PROMPT, ROADMAP_PROMPT, WIREFRAME_PROMPT, QA_PROMPT
)

client = AsyncOpenAI(api_key='your_openai_api_key')

async def run_agent(
    system_prompt: str,
    user_message: str,
    model: str = 'gpt-4o'
) -> str:
    response = await client.chat.completions.create(
        model=model,
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_message}
        ],
        temperature=0.3,   # Lower = more consistent, structured output
        max_tokens=4096
    )
    return response.choices[0].message.content


async def process_meeting(transcript: str, meeting_id: str) -> dict:
    # Step 1: Orchestrator analyzes transcript → structured JSON
    briefing_json = await run_agent(
        ORCHESTRATOR_PROMPT,
        f'Here is the full meeting transcript:\n{transcript}'
    )

    # Step 2: Run all 5 specialist agents IN PARALLEL for speed
    results = await asyncio.gather(
        run_agent(REQUIREMENTS_PROMPT, briefing_json),
        run_agent(AGILE_PROMPT, briefing_json),
        run_agent(COMPETITOR_PROMPT, briefing_json),
        run_agent(ROADMAP_PROMPT, briefing_json),
        run_agent(WIREFRAME_PROMPT, briefing_json),
    )

    brd, agile, competitors, roadmap, wireframes = results

    # Step 3: QA agent validates consistency across all outputs
    qa_notes = await run_agent(
        QA_PROMPT,
        f'BRD:\n{brd}\n\nAgile Plan:\n{agile}\n\nRoadmap:\n{roadmap}'
    )

    return {
        'meeting_id': meeting_id,
        'briefing': briefing_json,
        'brd': brd,
        'agile': agile,
        'competitors': competitors,
        'roadmap': roadmap,
        'wireframes': wireframes,
        'qa_notes': qa_notes
    }
```

### 7.2 FastAPI Main Entry Point

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import meetings, documents, agents

app = FastAPI(title="AI Requirements Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(meetings.router, prefix="/meetings")
app.include_router(documents.router, prefix="/documents")
app.include_router(agents.router, prefix="/agents")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

---

## 8. Environment Setup & Getting Started

### 8.1 Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- PostgreSQL 15+
- OpenAI API Key (GPT-4o access required)
- Recall.ai API Key (for Zoom bot)

### 8.2 Installation

```bash
# ── BACKEND SETUP ──────────────────────────────────────
cd backend
python -m venv venv && source venv/bin/activate

pip install fastapi uvicorn openai langchain httpx asyncpg \
            sqlalchemy python-dotenv pydantic alembic

# ── ENVIRONMENT VARIABLES (.env) ───────────────────────
OPENAI_API_KEY=sk-...
RECALL_API_KEY=your_recall_key
DATABASE_URL=postgresql://user:pass@localhost/ai_dashboard
NEXT_PUBLIC_API_URL=http://localhost:8000

# ── DATABASE SETUP ──────────────────────────────────────
alembic upgrade head

# ── START BACKEND ───────────────────────────────────────
uvicorn main:app --reload --port 8000

# ── FRONTEND SETUP ──────────────────────────────────────
cd frontend
npm install
npm run dev   # → http://localhost:3000
```

### 8.3 Required API Keys & Accounts

| Service | Purpose | Get It At | Estimated Cost |
|---------|---------|-----------|----------------|
| OpenAI | GPT-4o for all 6 agents | platform.openai.com | ~$0.01–0.05/meeting |
| Recall.ai | Zoom bot that joins calls | recall.ai | ~$0.10/min of meeting |
| PostgreSQL | Database | Neon.tech (free tier) | Free to start |
| Vercel | Frontend hosting | vercel.com | Free tier available |
| Railway | Backend hosting | railway.app | $5/month |

---

## 9. Development Timeline (Solo PM Building This)

| Week | Focus | Deliverable |
|------|-------|-------------|
| Week 1 | Backend foundation | FastAPI project, DB models, basic CRUD endpoints working |
| Week 2 | Zoom bot integration | Recall.ai integrated, bot can join meetings and return transcript |
| Week 3 | LLM agents | All 6 agents working with real GPT-4 calls, tested on sample transcripts |
| Week 4 | Frontend shell | Next.js dashboard with routing, meeting list, basic document viewer |
| Week 5 | Integration | Full flow connected: Zoom link → bot → agents → dashboard display |
| Week 6 | Polish + export | PDF export, markdown editor, responsive design, error handling |
| Week 7 | Testing | Test with real meetings, fix edge cases, tune prompts based on quality |
| Week 8 | Launch | Deploy to Vercel + Railway, custom domain, go live 🚀 |

---

## 10. Summary

This document is the complete blueprint for building the **AI Requirements Gathering Dashboard**. The system uses:

- **Recall.ai** to autonomously join Zoom meetings as a named bot participant
- **OpenAI Whisper** for real-time transcription with speaker diarization
- **6 specialized GPT-4o agents** running in parallel for fast post-meeting processing
- **FastAPI + PostgreSQL** backend with a clean REST API
- **Next.js 14** frontend dashboard with document viewing and inline editing

The entire system can be built solo in approximately **8 weeks**, with the most impactful work being the **prompt engineering** in Section 5 — which is fully production-ready and can be copy-pasted directly into your codebase.

### ✅ Recommended First Steps

1. Set up your OpenAI API key and test the **Orchestrator prompt** on a sample transcript
2. Create a **Recall.ai account** and test the bot joining a Zoom meeting
3. Scaffold the **FastAPI project** and **Next.js app** side by side
4. Build and iterate on each **agent prompt** using real meeting transcripts
5. Connect frontend to backend and do a full end-to-end test

---

*Document generated by AI Requirements Gathering Dashboard System*
*Stack: Next.js 14 + FastAPI + GPT-4o + Recall.ai*
