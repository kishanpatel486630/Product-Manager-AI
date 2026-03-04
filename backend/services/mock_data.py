"""
Mock AI data generator — produces realistic-looking documents
when OPENAI_API_KEY is not configured. Simulates processing delays.
"""

import asyncio
import random

MOCK_BRIEFING = """## Meeting Briefing
**Project**: {project_name}
**Client**: {client_name}
**Date**: Auto-generated from transcript analysis

### Key Discussion Points
1. Client needs a comprehensive digital solution for their business operations
2. Integration with existing tools and workflows is essential
3. Mobile-first approach requested by stakeholders
4. Timeline: Phase 1 delivery within 8-10 weeks
5. Budget considerations discussed — phased delivery preferred

### Stakeholders Identified
- Product Owner (Client Side)
- Technical Lead
- UX Designer
- Project Manager
- Development Team

### Risk Factors
- Tight timeline for Phase 1
- Third-party API integration dependencies
- User adoption and change management
"""

MOCK_BRD = """# Business Requirements Document (BRD)

## 1. Executive Summary
This document outlines the business and functional requirements for the **{project_name}** project, developed for **{client_name}**. The system will streamline operations, improve user engagement, and provide real-time analytics.

## 2. Business Objectives
| # | Objective | Priority | Success Metric |
|---|-----------|----------|----------------|
| BO-1 | Increase operational efficiency | High | 40% reduction in manual tasks |
| BO-2 | Improve user engagement | High | 25% increase in DAU |
| BO-3 | Real-time data visibility | Medium | Dashboard load < 2 seconds |
| BO-4 | Reduce support tickets | Medium | 30% decrease in Q1 |

## 3. Functional Requirements

### 3.1 User Management (FR-100)
- **FR-101**: User registration with email verification
- **FR-102**: Role-based access control (Admin, Manager, User)
- **FR-103**: SSO integration with Google/Microsoft
- **FR-104**: Profile management and preferences

### 3.2 Core Dashboard (FR-200)
- **FR-201**: Real-time metrics overview with KPI cards
- **FR-202**: Interactive charts (line, bar, pie) with date filtering
- **FR-203**: Customizable widget layout (drag & drop)
- **FR-204**: Export to PDF/CSV functionality

### 3.3 Task Management (FR-300)
- **FR-301**: Create, assign, and track tasks with deadlines
- **FR-302**: Kanban board view with drag-and-drop
- **FR-303**: Task dependencies and sub-tasks
- **FR-304**: Automated email/push notifications

### 3.4 Reporting & Analytics (FR-400)
- **FR-401**: Scheduled automated reports
- **FR-402**: Custom report builder
- **FR-403**: Data export in multiple formats
- **FR-404**: Trend analysis and forecasting

## 4. Non-Functional Requirements
| Requirement | Target |
|-------------|--------|
| Response Time | < 200ms for API calls |
| Uptime | 99.9% SLA |
| Scalability | Support 10,000+ concurrent users |
| Security | SOC 2 Type II compliance |
| Mobile | iOS 15+ / Android 12+ |

## 5. Assumptions & Constraints
- Cloud-hosted on AWS/Azure
- API-first architecture
- Data retention: 7 years minimum
"""

MOCK_AGILE = """# Agile Sprint Plan

## Project: {project_name}
**Methodology**: Scrum | **Sprint Duration**: 2 weeks | **Team Size**: 6

---

## 🏃 Sprint 1 — Foundation (Weeks 1-2)
**Sprint Goal**: Set up infrastructure and authentication

| Story ID | User Story | Points | Priority | Assignee |
|----------|-----------|--------|----------|----------|
| US-001 | As a user, I can register and verify my email | 5 | P0 | Backend Dev |
| US-002 | As a user, I can log in with SSO (Google/MS) | 8 | P0 | Backend Dev |
| US-003 | As an admin, I can manage user roles | 5 | P1 | Full Stack |
| US-004 | DevOps: CI/CD pipeline setup | 3 | P0 | DevOps |
| US-005 | Database schema design and migration | 5 | P0 | Backend Dev |

**Velocity Target**: 26 points

---

## 🏃 Sprint 2 — Core Dashboard (Weeks 3-4)
**Sprint Goal**: Build the main dashboard experience

| Story ID | User Story | Points | Priority | Assignee |
|----------|-----------|--------|----------|----------|
| US-006 | As a user, I see a KPI overview on login | 8 | P0 | Frontend Dev |
| US-007 | As a user, I can filter data by date range | 5 | P0 | Frontend Dev |
| US-008 | As a user, I can drag-and-drop dashboard widgets | 8 | P1 | Frontend Dev |
| US-009 | API: Dashboard data aggregation endpoints | 5 | P0 | Backend Dev |

**Velocity Target**: 26 points

---

## 🏃 Sprint 3 — Task Management (Weeks 5-6)
**Sprint Goal**: Deliver task management features

| Story ID | User Story | Points | Priority | Assignee |
|----------|-----------|--------|----------|----------|
| US-010 | As a user, I can create and assign tasks | 5 | P0 | Full Stack |
| US-011 | As a user, I can view tasks on a Kanban board | 8 | P0 | Frontend Dev |
| US-012 | As a user, I receive notifications for assignments | 5 | P1 | Backend Dev |
| US-013 | As a user, I can set task dependencies | 5 | P1 | Backend Dev |

**Velocity Target**: 23 points

---

## 🏃 Sprint 4 — Reports & Polish (Weeks 7-8)
**Sprint Goal**: Analytics, reports, and QA

| Story ID | User Story | Points | Priority | Assignee |
|----------|-----------|--------|----------|----------|
| US-014 | As a manager, I can generate custom reports | 8 | P0 | Full Stack |
| US-015 | As a user, I can export data to CSV/PDF | 5 | P1 | Frontend Dev |
| US-016 | Performance optimization and load testing | 5 | P0 | DevOps |
| US-017 | Bug fixes and UX refinement | 8 | P0 | All |

**Velocity Target**: 26 points

---

## 📊 Release Plan
- **MVP Release**: End of Sprint 4 (Week 8)
- **Beta Testing**: Weeks 9-10
- **Production Release**: Week 11
"""

MOCK_COMPETITORS = """# Competitive Analysis Report

## Project: {project_name} | Client: {client_name}

---

## 1. Market Landscape Overview

The project operates in a competitive SaaS market with several established players. Below is a detailed analysis of key competitors.

## 2. Competitor Matrix

| Feature | Our Solution | Competitor A (Asana) | Competitor B (Monday.com) | Competitor C (ClickUp) |
|---------|-------------|---------------------|--------------------------|----------------------|
| Task Management | ✅ Full | ✅ Full | ✅ Full | ✅ Full |
| Custom Dashboards | ✅ Drag & Drop | ⚠️ Limited | ✅ Full | ✅ Full |
| Real-time Analytics | ✅ Native | ❌ Add-on | ⚠️ Basic | ✅ Native |
| SSO Integration | ✅ Google/MS | ✅ Enterprise | ✅ Enterprise | ✅ Enterprise |
| Mobile App | ✅ Native | ✅ Native | ✅ Native | ✅ Native |
| API Access | ✅ RESTful | ✅ RESTful | ✅ RESTful | ✅ RESTful |
| **Pricing** | **$12/user** | **$24.99/user** | **$19/user** | **$12/user** |
| **AI Features** | **✅ Built-in** | **⚠️ Beta** | **⚠️ Basic** | **✅ Growing** |

## 3. SWOT Analysis

### Strengths
- 🟢 AI-powered automation reduces manual work by 40%
- 🟢 Competitive pricing at $12/user/month
- 🟢 Modern tech stack (React, FastAPI, PostgreSQL)
- 🟢 Custom analytics engine with real-time processing

### Weaknesses
- 🔴 New entrant — no existing brand recognition
- 🔴 Smaller feature set compared to mature competitors
- 🔴 Limited marketplace integrations at launch

### Opportunities
- 🟡 Growing demand for AI-native project tools
- 🟡 Enterprise segment underserved by current solutions
- 🟡 Vertical-specific customization potential

### Threats
- ⚫ Established competitors with deep pockets
- ⚫ Rapid AI feature development by competitors
- ⚫ Market consolidation through acquisitions

## 4. Strategic Recommendations
1. **Differentiate on AI**: Make AI the core experience, not a bolt-on
2. **Target mid-market**: 50-500 employee companies underserved by enterprise tools
3. **Build integrations early**: Slack, Teams, Jira, GitHub connectors
4. **Invest in onboarding**: In-app tutorials and templates for fast time-to-value
"""

MOCK_ROADMAP = """# Product Roadmap

## {project_name} — 12-Month Strategic Roadmap

---

## 🎯 Vision Statement
Build the most intelligent project management platform that leverages AI to automate routine work and surface actionable insights.

---

## Q1 (Months 1-3): Foundation 🏗️

### Month 1: Infrastructure & Auth
- [x] Cloud infrastructure setup (AWS)
- [x] CI/CD pipeline configuration
- [x] User authentication & authorization
- [x] Database design and migrations

### Month 2: Core Features
- [x] Dashboard with KPI cards
- [x] Basic task management (CRUD)
- [x] Team management & roles
- [ ] Email notification system

### Month 3: MVP Polish
- [ ] Kanban board view
- [ ] Basic reporting module
- [ ] Mobile responsive design
- [ ] Beta testing program launch

**Milestone**: 🚀 **MVP Launch** (End of Month 3)

---

## Q2 (Months 4-6): Growth 📈

### Month 4: Advanced Features
- [ ] Custom report builder
- [ ] Data export (CSV, PDF, Excel)
- [ ] Task dependencies & Gantt view
- [ ] Advanced search & filtering

### Month 5: Integrations
- [ ] Slack integration
- [ ] Google Calendar sync
- [ ] Webhook API for custom integrations
- [ ] Zapier connector

### Month 6: AI Phase 1
- [ ] AI task suggestions
- [ ] Smart workload balancing
- [ ] Automated status updates
- [ ] Meeting summary generator

**Milestone**: 🤖 **AI Features Beta** (End of Month 6)

---

## Q3 (Months 7-9): Scale 🚀

- [ ] Enterprise SSO (SAML/OIDC)
- [ ] Audit logging & compliance
- [ ] Advanced analytics dashboard
- [ ] Custom workflows engine
- [ ] Mobile native apps (iOS/Android)
- [ ] AI predictive analytics

**Milestone**: 🏢 **Enterprise Ready** (End of Month 9)

---

## Q4 (Months 10-12): Expand 🌍

- [ ] Marketplace for templates
- [ ] White-label capability
- [ ] Multi-language support
- [ ] Advanced AI assistants
- [ ] Partner API program
- [ ] SOC 2 certification

**Milestone**: 🌟 **v2.0 Launch** (End of Month 12)

---

## Key Metrics to Track
| Metric | Q1 Target | Q2 Target | Q3 Target | Q4 Target |
|--------|-----------|-----------|-----------|-----------|
| Active Users | 100 | 500 | 2,000 | 10,000 |
| MRR | $1.2K | $6K | $24K | $120K |
| NPS Score | 30 | 45 | 55 | 65 |
| Churn Rate | 15% | 10% | 7% | 5% |
"""

MOCK_WIREFRAMES = """# UI/UX Wireframe Specifications

## {project_name} — Interface Design Document

---

## 1. Design System

### Color Palette
| Role | Color | Hex | Usage |
|------|-------|-----|-------|
| Primary | Blue | `#2563EB` | CTAs, links, active states |
| Secondary | Slate | `#475569` | Text, borders |
| Success | Green | `#16A34A` | Positive states |
| Warning | Amber | `#D97706` | Alerts, cautions |
| Danger | Red | `#DC2626` | Errors, destructive actions |
| Background | Gray | `#F8FAFC` | Page background |

### Typography
- **Headings**: Inter Bold, 24/20/18/16px
- **Body**: Inter Regular, 14px, line-height 1.6
- **Mono**: JetBrains Mono, 13px (code blocks)

---

## 2. Page Layouts

### 2.1 Dashboard (Home)
```
┌──────────────────────────────────────────────┐
│  🔵 Logo    [Search...]        👤 Profile ▼  │
├────────┬─────────────────────────────────────┤
│        │  📊 Dashboard                        │
│  Nav   │  ┌─────┬─────┬─────┬─────┐         │
│        │  │ KPI │ KPI │ KPI │ KPI │         │
│  📊 Dash│  └─────┴─────┴─────┴─────┘         │
│  ✅ Tasks│  ┌──────────────┬────────────┐     │
│  📈 Rpts│  │  Line Chart  │  Pie Chart │     │
│  ⚙️ Set │  │  (Activity)  │  (Status)  │     │
│        │  └──────────────┴────────────┘     │
│        │  ┌─────────────────────────────┐   │
│        │  │  Recent Tasks Table          │   │
│        │  └─────────────────────────────┘   │
└────────┴─────────────────────────────────────┘
```

### 2.2 Task Board (Kanban)
```
┌──────────────────────────────────────────────┐
│  Kanban Board        [+ New Task]  [Filter ▼]│
├──────────┬──────────┬──────────┬─────────────┤
│ 📋 To Do │ 🔄 In    │ 👀 In    │ ✅ Done     │
│          │ Progress │ Review  │             │
│ ┌──────┐ │ ┌──────┐ │ ┌──────┐│ ┌──────┐   │
│ │Card 1│ │ │Card 3│ │ │Card 5││ │Card 7│   │
│ └──────┘ │ └──────┘ │ └──────┘│ └──────┘   │
│ ┌──────┐ │ ┌──────┐ │         │ ┌──────┐   │
│ │Card 2│ │ │Card 4│ │         │ │Card 8│   │
│ └──────┘ │ └──────┘ │         │ └──────┘   │
└──────────┴──────────┴──────────┴─────────────┘
```

### 2.3 Analytics Dashboard
```
┌──────────────────────────────────────────────┐
│  Analytics   [Date Range ▼]  [Export 📥]     │
├──────────────────────────────────────────────┤
│  ┌────────────────────────────────────────┐  │
│  │        Area Chart — Trends Over Time   │  │
│  └────────────────────────────────────────┘  │
│  ┌──────────────────┬─────────────────────┐  │
│  │  Bar Chart        │  Donut Chart        │  │
│  │  (By Category)    │  (Distribution)     │  │
│  └──────────────────┴─────────────────────┘  │
│  ┌────────────────────────────────────────┐  │
│  │  Data Table with Sorting & Pagination  │  │
│  └────────────────────────────────────────┘  │
└──────────────────────────────────────────────┘
```

---

## 3. Component Specifications

### Primary Button
- Size: 40px height, 16px padding horizontal
- Border Radius: 8px
- Font: Inter Semibold, 14px
- States: Default → Hover (darken 10%) → Active (darken 15%) → Disabled (50% opacity)
- Transition: 150ms ease-in-out

### Input Field
- Size: 40px height
- Border: 1px solid `#D1D5DB`
- Focus: 2px ring `#2563EB` with 20% opacity
- Border Radius: 8px

### Card Component
- Background: White
- Border: 1px solid `#E5E7EB`
- Border Radius: 12px
- Shadow: `0 1px 3px rgba(0,0,0,0.1)`
- Padding: 24px
- Hover: Shadow increases to `0 4px 12px rgba(0,0,0,0.1)`

---

## 4. Responsive Breakpoints
| Breakpoint | Width | Layout |
|------------|-------|--------|
| Mobile | < 640px | Single column, bottom nav |
| Tablet | 640-1024px | Collapsed sidebar, 2-col grid |
| Desktop | > 1024px | Full sidebar, 3-4 col grid |

## 5. Accessibility Requirements
- WCAG 2.1 AA compliance
- Minimum contrast ratio: 4.5:1
- All interactive elements keyboard accessible
- ARIA labels for screen readers
- Focus indicators visible on all interactive elements
"""

MOCK_QA_NOTES = """# QA Validation Report

## Project: {project_name} | Quality Assurance Review

---

## ✅ Overall Assessment: **PASS** (Score: 92/100)

---

## 1. Requirements Completeness

| Check | Status | Notes |
|-------|--------|-------|
| All user stories have acceptance criteria | ✅ Pass | 17/17 stories verified |
| Non-functional requirements defined | ✅ Pass | Performance, security, scalability covered |
| Edge cases identified | ⚠️ Minor | Need offline mode handling specification |
| API contracts documented | ✅ Pass | RESTful API with OpenAPI spec |
| Data model validated | ✅ Pass | Normalized schema, proper indexing |

## 2. Sprint Plan Consistency

| Check | Status | Notes |
|-------|--------|-------|
| Stories align with BRD requirements | ✅ Pass | Full traceability matrix verified |
| Sprint velocity is realistic | ✅ Pass | 23-26 points/sprint with 6-person team |
| Dependencies mapped correctly | ⚠️ Minor | Sprint 3 has implicit dependency on Sprint 2 API |
| Acceptance criteria are testable | ✅ Pass | All criteria are specific and measurable |

## 3. Roadmap Feasibility

| Check | Status | Notes |
|-------|--------|-------|
| Timeline realistic for scope | ✅ Pass | Phased approach with clear milestones |
| Resource allocation adequate | ✅ Pass | Team size matches velocity needs |
| Risk mitigation planned | ⚠️ Minor | Need contingency plan for AI feature delays |
| Market timing appropriate | ✅ Pass | AI market growing, good entry window |

## 4. Identified Issues

### 🟡 Minor Issues (3)
1. **Offline handling**: BRD should specify behavior when internet connection is lost
2. **Sprint 3 dependency**: Kanban board depends on Sprint 2 API — add explicit dependency
3. **AI feature contingency**: Add fallback plan if AI model performance is below threshold

### 🟢 Recommendations
1. Add error state wireframes for all main screens
2. Include performance budget in NFRs (bundle size < 500KB)
3. Add data migration plan for existing client data
4. Consider A/B testing framework for future optimization

---

## 5. Sign-off
- ✅ Requirements: Complete and consistent
- ✅ Agile Plan: Well-structured and achievable
- ✅ Roadmap: Realistic with good phasing
- ✅ Wireframes: Comprehensive coverage
- ⚠️ Minor items: 3 non-blocking issues to address in Sprint 1
"""


async def mock_process_meeting(transcript: str, meeting_id: str, progress_callback=None) -> dict:
    """
    Simulate AI agent processing with realistic delays.
    Returns mock documents that look like real AI output.
    """
    from services.orchestrator import init_progress, update_progress

    # Extract project/client from transcript or use defaults
    project_name = "Project"
    client_name = "Client"

    init_progress(meeting_id)

    # Step 1: Orchestrator (2-3 sec delay)
    update_progress(meeting_id, "orchestrator", "running")
    await asyncio.sleep(random.uniform(2.0, 3.0))
    briefing = MOCK_BRIEFING.format(project_name=project_name, client_name=client_name)
    update_progress(meeting_id, "orchestrator", "completed")

    # Step 2: 5 parallel agents (3-6 sec each, staggered)
    for name in ["requirements", "agile", "competitors", "roadmap", "wireframes"]:
        update_progress(meeting_id, name, "running")

    async def mock_agent(agent_name, template, delay):
        await asyncio.sleep(delay)
        update_progress(meeting_id, agent_name, "completed")
        return template.format(project_name=project_name, client_name=client_name)

    results = await asyncio.gather(
        mock_agent("requirements", MOCK_BRD, random.uniform(3.0, 5.0)),
        mock_agent("agile", MOCK_AGILE, random.uniform(3.5, 5.5)),
        mock_agent("competitors", MOCK_COMPETITORS, random.uniform(4.0, 6.0)),
        mock_agent("roadmap", MOCK_ROADMAP, random.uniform(3.0, 5.0)),
        mock_agent("wireframes", MOCK_WIREFRAMES, random.uniform(4.0, 6.0)),
    )

    brd, agile, competitors, roadmap, wireframes = results

    # Step 3: QA Agent (2-3 sec)
    update_progress(meeting_id, "qa", "running")
    await asyncio.sleep(random.uniform(2.0, 3.0))
    qa_notes = MOCK_QA_NOTES.format(project_name=project_name, client_name=client_name)
    update_progress(meeting_id, "qa", "completed")

    return {
        "meeting_id": meeting_id,
        "briefing": briefing,
        "brd": brd,
        "agile": agile,
        "competitors": competitors,
        "roadmap": roadmap,
        "wireframes": wireframes,
        "qa_notes": qa_notes,
    }
