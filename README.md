# 🤖 AI Requirements Gathering Dashboard

> **Autonomous AI-powered system** that joins Zoom meetings, processes conversations, and generates professional product documentation — all without manual PM intervention.

**Stack:** Next.js 14 + FastAPI + GPT-4o + Recall.ai + PostgreSQL

---

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# 1. Set your API keys
cp backend/.env.example backend/.env
# Edit backend/.env with your OPENAI_API_KEY and RECALL_API_KEY

# 2. Start everything
docker-compose up --build

# Frontend: http://localhost:3000
# Backend:  http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

#### Prerequisites

- **Node.js 18+** and npm
- **Python 3.11+**
- **PostgreSQL 15+** (or use Docker just for the DB: `docker-compose up db`)

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy and edit .env
copy .env.example .env
# Add your OPENAI_API_KEY and RECALL_API_KEY

# Start server
uvicorn main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Open **http://localhost:3000** in your browser.

---

## ✅ Verified Windows Start Guide (Local)

This is the fastest way to run the current project on Windows without Docker.

### 1) Start Backend (Terminal A)

```powershell
cd d:\Ai-PM\backend
.\venv\Scripts\python -m uvicorn main:app --port 8000
```

Backend URLs:
- API: http://127.0.0.1:8000
- Docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

### 2) Start Frontend (Terminal B)

```powershell
cd d:\Ai-PM\frontend
npx next dev -p 3001
```

Frontend URL:
- UI: http://127.0.0.1:3001

### 3) Start QA-Sentinel (Terminal C) — Required for "LLM Connected" status

```powershell
d:\Ai-PM\backend\venv\Scripts\python.exe d:\Ai-PM\qa-sentinel\demo_server.py
```

QA-Sentinel URL:
- API: http://127.0.0.1:8001
- Health: http://127.0.0.1:8001/health

> The QA AI page auto-detects the connection and shows **"QA-Sentinel Connected"** within 3 seconds of the page loading. You do **not** need to click Retry manually.

### 4) Quick Health Check

```powershell
try { (Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:8000/health -TimeoutSec 5).StatusCode } catch { "Backend DOWN" }
try { (Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:3001 -TimeoutSec 5).StatusCode } catch { "Frontend DOWN" }
try { (Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:8001/health -TimeoutSec 5).StatusCode } catch { "Sentinel DOWN" }
```

Expected: all three commands return `200`.

### If Backend Fails with PostgreSQL/ConnectionRefused

Run with explicit SQLite env vars (works even if terminal cwd is not `backend`):

```powershell
$env:DATABASE_URL='sqlite+aiosqlite:///d:/Ai-PM/backend/ai_dashboard.db'
$env:FRONTEND_URL='http://localhost:3001'
d:\Ai-PM\backend\venv\Scripts\python.exe -m uvicorn main:app --app-dir d:\Ai-PM\backend --port 8000
```

### Stop Servers

- Press `Ctrl + C` in each terminal running backend/frontend.

---

## 📋 Features

| Feature                    | Description                                                              |
| -------------------------- | ------------------------------------------------------------------------ |
| 🤖 **Zoom Bot**            | Autonomously joins Zoom meetings via Recall.ai                           |
| 🎙️ **Transcription**       | Real-time audio → text via Whisper API                                   |
| 📄 **BRD/FRD**             | Auto-generated business & functional requirements                        |
| 📊 **Agile Plan**          | Sprint plan with user stories, story points, Gherkin acceptance criteria |
| 🔍 **Competitor Analysis** | Market research with feature comparison matrix                           |
| 🗺️ **Roadmap**             | MVP → V1 → V2 development roadmap with tech stack recommendations        |
| 🎨 **Wireframes**          | Screen-by-screen UI/UX descriptions with ASCII wireframes                |
| ✅ **QA Validation**       | Cross-document consistency checking                                      |
| ✏️ **Inline Editing**      | PM can edit any generated document directly                              |
| 📥 **Export**              | Download documents as Markdown files                                     |
| 📋 **Paste Mode**          | Skip Zoom — paste a transcript directly for testing                      |

---

## 🏗️ Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Next.js 14  │────▶│   FastAPI     │────▶│  PostgreSQL  │
│  Frontend    │◀────│   Backend     │◀────│  Database    │
│  :3000       │     │  :8000        │     │  :5432       │
└──────────────┘     └──────┬───────┘     └──────────────┘
                            │
                    ┌───────┴────────┐
                    │  AI Agents     │
                    │  (GPT-4o x6)   │
                    │                │
                    │  1. Orchestrator│
                    │  2. Requirements│
                    │  3. Agile      │
                    │  4. Competitors│
                    │  5. Roadmap    │
                    │  6. Wireframes │
                    │  7. QA         │
                    └───────┬────────┘
                            │
                    ┌───────┴────────┐
                    │  Recall.ai     │
                    │  (Zoom Bot)    │
                    └────────────────┘
```

---

## 📁 Project Structure

```
Ai-PM/
├── docker-compose.yml
├── backend/
│   ├── main.py                     # FastAPI entry point
│   ├── config.py                   # Settings from .env
│   ├── database.py                 # Async SQLAlchemy setup
│   ├── schemas.py                  # Pydantic request/response models
│   ├── models/
│   │   ├── meeting.py              # Meeting DB model
│   │   └── document.py             # Document DB model
│   ├── routers/
│   │   ├── meetings.py             # Meeting CRUD + bot control
│   │   ├── documents.py            # Document CRUD + editing
│   │   └── agents.py               # Agent progress tracking
│   ├── services/
│   │   ├── zoom_bot.py             # Recall.ai integration
│   │   ├── transcription.py        # Whisper API
│   │   ├── orchestrator.py         # Multi-agent coordinator
│   │   └── agents/
│   │       └── prompts.py          # All 7 agent system prompts
│   └── alembic/                    # Database migrations
├── frontend/
│   ├── app/
│   │   ├── layout.tsx              # Root layout + sidebar
│   │   ├── page.tsx                # Dashboard home
│   │   ├── settings/page.tsx       # Settings page
│   │   └── meetings/
│   │       ├── new/page.tsx        # New meeting form
│   │       ├── history/page.tsx    # Meeting history list
│   │       └── [id]/
│   │           ├── page.tsx        # Meeting detail + processing
│   │           └── documents/
│   │               ├── brd/        # BRD/FRD viewer
│   │               ├── agile/      # Agile plan viewer
│   │               ├── competitors/# Competitor analysis
│   │               ├── roadmap/    # Roadmap viewer
│   │               └── wireframes/ # Wireframe viewer
│   ├── components/
│   │   ├── Sidebar.tsx
│   │   ├── MeetingCard.tsx
│   │   ├── ProcessingStatus.tsx
│   │   ├── DocumentViewer.tsx
│   │   └── ExportButton.tsx
│   └── lib/
│       ├── api.ts                  # Axios API client
│       ├── types.ts                # TypeScript interfaces
│       └── utils.ts                # Utilities
```

---

## 🔑 Required API Keys

| Service       | Purpose                   | Get It At                                          |
| ------------- | ------------------------- | -------------------------------------------------- |
| **OpenAI**    | GPT-4o for all AI agents  | [platform.openai.com](https://platform.openai.com) |
| **Recall.ai** | Zoom bot that joins calls | [recall.ai](https://recall.ai)                     |

---

## 🧪 Testing Without Zoom

You can test the full AI pipeline without a Zoom account:

1. Go to **New Meeting** → select **"Paste Transcript"** mode
2. Paste any meeting transcript
3. Click **"Process Transcript with AI"**
4. Watch the 7 AI agents process in real-time
5. View all generated documents

---

## 📡 API Endpoints

| Method  | Endpoint                           | Description                |
| ------- | ---------------------------------- | -------------------------- |
| `POST`  | `/meetings/start`                  | Start bot, join Zoom       |
| `GET`   | `/meetings/history`                | List all meetings          |
| `GET`   | `/meetings/{id}`                   | Get meeting details        |
| `GET`   | `/meetings/{id}/status`            | Check processing status    |
| `POST`  | `/meetings/{id}/process`           | Trigger AI processing      |
| `POST`  | `/meetings/{id}/upload-transcript` | Upload transcript directly |
| `GET`   | `/documents/{meeting_id}`          | Get all generated docs     |
| `GET`   | `/documents/{meeting_id}/{type}`   | Get specific document      |
| `PATCH` | `/documents/{id}`                  | Edit a document            |
| `GET`   | `/agents/{meeting_id}/progress`    | Real-time agent progress   |
| `GET`   | `/health`                          | Health check               |

---

## 📄 License

MIT License — use freely for personal or commercial projects.
