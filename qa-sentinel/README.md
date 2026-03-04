# 🛡️ QA-Sentinel — AI-Powered QA Testing Assistant

> A standalone, fine-tuned LLM system that generates comprehensive test cases, finds gaps in requirements, and acts as your senior QA mentor.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Setup](#quick-setup)
- [Running the Pipeline](#running-the-pipeline)
- [Starting the API Server](#starting-the-api-server)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Project Structure](#project-structure)

---

## Overview

QA-Sentinel is a 3-layer AI system:

1. **Fine-Tuned LLM** — Meta-Llama-3.1-8B-Instruct + QLoRA adapters trained on QA testing data
2. **RAG Memory** — ChromaDB vector store for project-specific context
3. **Scraped Knowledge Base** — Web-scraped QA best practices, bug patterns, and testing standards

### Key Features

- 🧪 **Dynamic Test Case Generation** — Not fixed/canned. Generates test cases based on YOUR project specs
- 📂 **Upload & Analyze** — Upload .md, .txt, .pdf, .docx files for context-aware analysis
- 🌍 **Multilingual** — English, Hindi, Gujarati
- 🎭 **Human Tone** — Mentor + storyteller personality, empathetic and clear
- 📊 **Structured Output** — Categorized test cases with TC-XXX-NNN IDs and priority levels

---

## Architecture

```
┌──────────────────────────────────────────────────┐
│                  User Input                       │
│    (Question / Project file / Bug report)         │
└──────────────────┬───────────────────────────────┘
                   │
         ┌─────────▼─────────┐
         │    RAG Retriever    │◀── Project files (ChromaDB)
         └─────────┬─────────┘
                   │ enriched prompt
         ┌─────────▼─────────┐
         │   QA-Sentinel LLM  │◀── Fine-tuned Llama 3.1 8B
         └─────────┬─────────┘
                   │
         ┌─────────▼─────────┐
         │ Response Formatter  │
         └─────────┬─────────┘
                   │
         ┌─────────▼─────────┐
         │   Structured Output │
         │  (Test cases, gaps,  │
         │   recommendations)   │
         └──────────────────────┘
```

---

## Prerequisites

| Requirement | Minimum              | Recommended          |
| ----------- | -------------------- | -------------------- |
| Python      | 3.10                 | 3.11                 |
| RAM         | 16 GB                | 32 GB                |
| GPU VRAM    | 16 GB (for training) | 24 GB                |
| Disk Space  | 20 GB                | 50 GB                |
| OS          | Windows/Linux/macOS  | Linux (for training) |

> **Note**: For inference only (no training), you can run in **RAG-only mode** with just CPU and 8GB RAM.

---

## Quick Setup

### 1. Create Python Environment

```bash
# Create conda environment
conda create -n qa-sentinel python=3.11 -y
conda activate qa-sentinel

# Or use venv
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
```

### 2. Install Dependencies

```bash
cd qa-sentinel
pip install -r requirements.txt

# Install Playwright browsers (for web scraping)
playwright install chromium
```

### 3. Configure Environment

```bash
# Copy the example env
copy .env.example .env      # Windows
cp .env.example .env        # Linux/macOS

# Edit .env with your tokens
# HUGGINGFACE_TOKEN — Required for model download
# GITHUB_TOKEN — Optional, for scraping GitHub issues
```

### 4. Get Hugging Face Token

1. Go to [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Create a new token with `read` access
3. Accept the Llama 3.1 license at [meta-llama/Meta-Llama-3.1-8B-Instruct](https://huggingface.co/meta-llama/Meta-Llama-3.1-8B-Instruct)
4. Add token to `.env` file

---

## Running the Pipeline

### Full Pipeline (Scrape → Clean → Prepare → Train → Evaluate)

```bash
python run_pipeline.py
```

### Individual Steps

```bash
# Only scrape and clean data
python run_pipeline.py --only-scrape

# Skip scraping (use existing data)
python run_pipeline.py --skip-scrape

# Only prepare the training dataset
python run_pipeline.py --only-prepare

# Skip training (just scrape + prepare + evaluate existing model)
python run_pipeline.py --skip-train

# Only evaluate existing model
python run_pipeline.py --only-eval
```

### Pipeline Flags

| Flag             | Description                              |
| ---------------- | ---------------------------------------- |
| `--skip-scrape`  | Skip web scraping, use existing raw data |
| `--skip-clean`   | Skip data cleaning step                  |
| `--skip-train`   | Skip model training                      |
| `--only-scrape`  | Only run scraping and cleaning           |
| `--only-prepare` | Only prepare the training dataset        |
| `--only-eval`    | Only run model evaluation                |

---

## Starting the API Server

### Basic Start

```bash
python run_server.py
```

### With Options

```bash
# Development mode with auto-reload
python run_server.py --reload

# Custom port
python run_server.py --port 9000

# Debug logging
python run_server.py --log-level debug
```

### Server Options

| Flag          | Default | Description                 |
| ------------- | ------- | --------------------------- |
| `--host`      | 0.0.0.0 | Host to bind to             |
| `--port`      | 8001    | Port to bind to             |
| `--reload`    | false   | Auto-reload on code changes |
| `--workers`   | 1       | Number of worker processes  |
| `--log-level` | info    | Log level                   |

Once running, visit:

- **API Docs**: http://localhost:8001/docs
- **Health Check**: http://localhost:8001/health

---

## API Reference

### 🔍 POST /api/analyze — Generate Test Cases

```json
// Request
{
  "question": "Generate test cases for a login feature with email and password",
  "project_id": "my-project",      // optional
  "session_id": "abc-123",         // optional, for conversation continuity
  "language": "english",            // optional: english, hindi, gujarati
  "max_tokens": 2048,              // optional
  "temperature": 0.7               // optional
}

// Response
{
  "answer": "## 🔍 Test Case Analysis...\n\n**TC-UI-001: ...**",
  "session_id": "abc-123",
  "stats": {
    "test_cases": 12,
    "gaps": 3,
    "word_count": 450
  }
}
```

### 💬 POST /api/chat — Chat with QA Mentor

```json
// Request
{
  "message": "What is boundary value analysis?",
  "session_id": "abc-123"          // optional
}

// Response
{
  "reply": "Great question! Boundary value analysis...",
  "session_id": "abc-123",
  "turn_count": 1
}
```

### 📁 POST /api/upload/{project_id} — Upload Project File

```bash
curl -X POST http://localhost:8001/api/upload/my-project \
  -F "file=@path/to/spec.md"
```

### 📋 GET /api/projects — List Projects

```json
// Response
{
  "projects": [
    {
      "id": "my-project",
      "stats": { "chunks": 42, "files": ["spec.md", "requirements.txt"] }
    }
  ]
}
```

### Other Endpoints

| Method | Endpoint                           | Description           |
| ------ | ---------------------------------- | --------------------- |
| GET    | `/`                                | System info           |
| GET    | `/health`                          | Health check          |
| GET    | `/api/chat/{session_id}/history`   | Get chat history      |
| DELETE | `/api/chat/{session_id}`           | Clear chat session    |
| GET    | `/api/chat/sessions`               | List all sessions     |
| POST   | `/api/upload/{project_id}/bulk`    | Upload multiple files |
| POST   | `/api/upload/{project_id}/text`    | Upload raw text       |
| GET    | `/api/projects/{project_id}`       | Project details       |
| DELETE | `/api/projects/{project_id}`       | Delete project        |
| POST   | `/api/projects/{project_id}/query` | Query project context |

---

## Testing

### Run All Tests

```bash
# Make sure the server is running for API tests
python run_server.py &

# Run tests
pytest tests/ -v --tb=short
```

### Run Specific Test Files

```bash
# Unit tests (model, RAG, formatter)
pytest tests/test_model.py -v

# API integration tests (requires running server)
pytest tests/test_api.py -v
```

---

## Project Structure

```
qa-sentinel/
├── data/
│   ├── raw/                  # Scraped raw data
│   ├── processed/            # Cleaned data
│   ├── uploads/              # User-uploaded project files
│   └── vector_store/         # ChromaDB persistence
│
├── scraper/
│   ├── sources.json          # URLs and repos to scrape
│   ├── scrape_qa_sites.py    # Web + GitHub scraper
│   └── clean_data.py         # Data cleaning pipeline
│
├── training/
│   ├── config.yaml           # Training hyperparameters
│   ├── prepare_dataset.py    # Build JSONL training data
│   ├── train.py              # QLoRA fine-tuning script
│   └── evaluate.py           # Model evaluation suite
│
├── rag/
│   ├── build_vectorstore.py  # ChromaDB vector store
│   ├── document_loader.py    # Multi-format file loader
│   └── retriever.py          # High-level RAG interface
│
├── model/
│   ├── personality.py        # Response personality engine
│   ├── response_formatter.py # Output formatting & cleanup
│   └── qa_sentinel.py        # Core QA-Sentinel class
│
├── api/
│   ├── main.py               # FastAPI application
│   └── routes/
│       ├── analyze.py        # /api/analyze endpoint
│       ├── chat.py           # /api/chat endpoint
│       ├── upload.py         # /api/upload endpoint
│       └── projects.py       # /api/projects endpoint
│
├── tests/
│   ├── test_model.py         # Unit tests
│   ├── test_api.py           # Integration tests
│   └── test_cases/
│       └── golden_tests.json # Golden test cases
│
├── run_pipeline.py           # Full training pipeline
├── run_server.py             # API server launcher
├── requirements.txt          # Python dependencies
├── .env.example              # Environment template
└── README.md                 # This file
```

---

## 🚀 Quick Start (TL;DR)

```bash
# 1. Setup
conda create -n qa-sentinel python=3.11 -y
conda activate qa-sentinel
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env with your HUGGINGFACE_TOKEN

# 3. Start server (RAG-only mode — no GPU needed)
python run_server.py

# 4. Test it
curl -X POST http://localhost:8001/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"question": "Generate test cases for a user login feature"}'
```

---

## Modes of Operation

| Mode                 | Requirements   | How to Use                            |
| -------------------- | -------------- | ------------------------------------- |
| **RAG-only**         | CPU, 8GB RAM   | Start server without fine-tuned model |
| **Base Model + RAG** | GPU, 16GB VRAM | Set `USE_BASE_MODEL=true` in .env     |
| **Fine-tuned + RAG** | GPU, 16GB VRAM | Run pipeline first, then start server |

---

## 📝 License

Internal project — not for distribution.
