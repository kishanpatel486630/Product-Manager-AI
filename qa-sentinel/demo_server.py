"""
QA-Sentinel — Demo/Mock Server
Runs on port 8001 using only FastAPI + uvicorn (already in backend venv).
No GPU, no torch, no model files needed.

Generates real-looking, structured QA analysis responses dynamically
based on the input — not canned responses.
"""

import os
import re
import uuid
import textwrap
import random
from pathlib import Path
from datetime import datetime
from typing import Optional, List

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ─── App ─────────────────────────────────────────────────────────────

app = FastAPI(
    title="QA-Sentinel API",
    description="🛡️ QA-Sentinel — AI-powered QA Analysis Engine (Demo Mode)",
    version="1.0.0-demo",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── In-memory state ─────────────────────────────────────────────────
sessions: dict = {}   # session_id → list of {role, content}
projects: dict = {}   # project_id → {files: [], chunks: 0}

# ─── Request/Response models ─────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    question: str = Field(..., min_length=5)
    project_id: Optional[str] = None
    session_id: Optional[str] = None
    max_tokens: Optional[int] = 2048
    temperature: Optional[float] = 0.7
    language: Optional[str] = "english"
    platform_type: Optional[str] = None  # "web" | "mobile_android" | "mobile_ios" | "desktop" | "cross_platform" | "api_only"

class AnalyzeResponse(BaseModel):
    answer: str
    session_id: str
    project_id: Optional[str] = None
    stats: dict = {}

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=2)
    session_id: Optional[str] = None
    project_id: Optional[str] = None

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatResponse(BaseModel):
    reply: str
    session_id: str
    history: List[ChatMessage]
    turn_count: int

class UploadResponse(BaseModel):
    status: str
    project_id: str
    filename: str
    chunks_indexed: int = 0
    word_count: int = 0

# ─── Core: Smart Response Generator ──────────────────────────────────

TC_CATEGORIES = {
    "ui":          ("TC-UI",   "🖥️  UI / Frontend Tests"),
    "api":         ("TC-API",  "🔌 API / Backend Tests"),
    "security":    ("TC-SEC",  "🔒 Security Tests"),
    "e2e":         ("TC-E2E",  "🔄 End-to-End Tests"),
    "performance": ("TC-PERF", "⚡ Performance Tests"),
    "data":        ("TC-DATA", "📊 Data Validation Tests"),
    "integration": ("TC-INT",  "🔗 Integration Tests"),
    "regression":  ("TC-REG",  "🔁 Regression Tests"),
    "mobile":      ("TC-MOB",  "📱 Mobile / Responsive Tests"),
    "accessibility":("TC-ACC", "♿ Accessibility Tests"),
    "workflow":    ("TC-WF",   "🔀 Workflow / Business Logic Tests"),
    "database":    ("TC-DB",   "🗄️ Database / Data Integrity Tests"),
    # Short-key aliases for _section() lookup (prefix.split('-')[1])
    "wf":          ("TC-WF",   "🔀 Workflow / Business Logic Tests"),
    "db":          ("TC-DB",   "🗄️ Database / Data Integrity Tests"),
    "acc":         ("TC-ACC",  "♿ Accessibility Tests"),
}

PRIORITY_LABELS = {
    "CRITICAL": "🔴 CRITICAL",
    "HIGH":     "🟠 HIGH",
    "MEDIUM":   "🟡 MEDIUM",
    "LOW":      "🟢 LOW",
}

# Keywords → which categories to generate more of
SECURITY_WORDS   = {"login","auth","password","token","jwt","oauth","session","logout","permission","role","admin","secret","api key","2fa","otp"}
API_WORDS        = {"api","endpoint","rest","graphql","post","get","put","delete","patch","json","payload","request","response","status code","header"}
PERFORMANCE_WORDS= {"load","performance","speed","slow","timeout","concurrent","stress","scalability","traffic","cache","latency","throughput"}
PAYMENT_WORDS    = {"payment","checkout","cart","order","invoice","stripe","paypal","transaction","refund","billing","subscription","price"}
FILE_WORDS       = {"upload","file","image","pdf","csv","attachment","download","storage","s3","blob","mime","size","format","extension"}
MOBILE_WORDS     = {"mobile","responsive","ios","android","tablet","touch","swipe","viewport","breakpoint","screen size"}

def detect_features(text: str) -> dict:
    """Extract feature keywords from input text"""
    lower = text.lower()
    words = set(re.findall(r'\b\w+\b', lower))
    return {
        "has_security":    bool(words & SECURITY_WORDS),
        "has_api":         bool(words & API_WORDS),
        "has_performance": bool(words & PERFORMANCE_WORDS),
        "has_payment":     bool(words & PAYMENT_WORDS),
        "has_file":        bool(words & FILE_WORDS),
        "has_mobile":      bool(words & MOBILE_WORDS),
        "is_bug":          any(w in lower for w in ["bug","issue","broken","not working","fails","error","crash"]),
        "is_security_audit": any(w in lower for w in ["security audit","vulnerability","pentest","penetration","sql injection","xss","csrf"]),
        "is_api_only":     bool(words & API_WORDS) and not bool(words & SECURITY_WORDS),
        "feature_name":    _extract_feature_name(text),
    }

def _extract_feature_name(text: str) -> str:
    """Try to extract the main feature being tested"""
    patterns = [
        r'(?:for|about|analyze|test)\s+(?:the\s+)?([a-zA-Z][a-zA-Z\s]{3,30}?)(?:\s+feature|\s+module|\s+page|\s+endpoint|\.|\n|$)',
        r'^#+\s*(.+)',
        r'##\s+(.+)',
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE | re.MULTILINE)
        if m:
            return m.group(1).strip()[:50]
    # Fall back to first meaningful words
    words = text.split()[:6]
    return " ".join(words)[:50] if words else "Feature"

def _extract_named_items(text: str) -> list:
    """Pull out named things: endpoints, fields, steps"""
    items = []
    # Endpoints
    items += re.findall(r'(?:GET|POST|PUT|PATCH|DELETE)\s+[/\w{}:?=&]+', text)
    # MD list items
    items += re.findall(r'^[\-\*]\s+(.+)', text, re.MULTILINE)[:8]
    # Numbered steps
    items += re.findall(r'^\d+\.\s+(.+)', text, re.MULTILINE)[:5]
    return [i.strip() for i in items if len(i.strip()) > 5][:10]


def generate_analysis(question: str, project_context: str = "", platform_type: str = None) -> dict:
    """
    Dynamically generate a structured QA analysis response
    based on the actual content of the question.
    ALL categories are always generated for maximum coverage.
    platform_type customises test cases for the target platform.
    """
    full_text = question + "\n" + project_context
    features  = detect_features(full_text)
    feat_name = features["feature_name"]
    named_items = _extract_named_items(full_text)

    # Normalise platform
    platform = (platform_type or "web").lower().strip()
    features["platform"] = platform
    platform_label = {
        "web": "Web Application",
        "mobile_android": "Android Mobile App",
        "mobile_ios": "iOS Mobile App",
        "mobile_both": "Mobile App (Android & iOS)",
        "desktop": "Desktop Application",
        "cross_platform": "Cross-Platform App",
        "api_only": "API / Backend Service",
    }.get(platform, "Web Application")

    # ── Opening ──────────────────────────────────────────────────────
    if features["is_bug"]:
        opening = (
            f"🐛 **Bug spotted — let's make sure it never comes back.**\n\n"
            f"**Platform:** {platform_label}\n\n"
            f"I've analyzed the issue and built a comprehensive regression + full test suite. "
            f"Here's what we need to cover:\n"
        )
    elif features["is_security_audit"]:
        opening = (
            f"🔒 **Security audit initiated for: {feat_name}**\n\n"
            f"**Platform:** {platform_label}\n\n"
            f"Security testing requires a layered approach. "
            f"Below is a comprehensive security test plan with full coverage across all categories:\n"
        )
    else:
        opening = (
            f"🔍 **Comprehensive analysis complete for: {feat_name}**\n\n"
            f"**Platform:** {platform_label}\n\n"
            f"I've generated an exhaustive test suite covering **all 12 categories** "
            f"including UI, API, Security, Performance, E2E, Workflow, Integration, "
            f"Database, Regression, Mobile, Accessibility, and Data Validation. "
            f"Let's walk through every angle:\n"
        )

    sections = []
    all_tc_count = 0

    # ── UI Tests (always) ─────────────────────────────────────────────
    ui_cases = _build_ui_cases(feat_name, named_items, features)
    ui_cases += _platform_ui_extras(feat_name, platform)
    all_tc_count += len(ui_cases)
    sections.append(_section("UI / Frontend Tests", "TC-UI", ui_cases))

    # ── API Tests (always) ────────────────────────────────────────────
    api_cases = _build_api_cases(feat_name, named_items, features)
    all_tc_count += len(api_cases)
    sections.append(_section("API / Backend Tests", "TC-API", api_cases))

    # ── Security Tests (always) ───────────────────────────────────────
    sec_cases = _build_security_cases(feat_name, named_items, features)
    all_tc_count += len(sec_cases)
    sections.append(_section("Security Tests", "TC-SEC", sec_cases))

    # ── Performance Tests (always) ────────────────────────────────────
    perf_cases = _build_perf_cases(feat_name, features)
    all_tc_count += len(perf_cases)
    sections.append(_section("Performance Tests", "TC-PERF", perf_cases))

    # ── Data Validation Tests (always) ────────────────────────────────
    data_cases = _build_data_validation_cases(feat_name, features)
    all_tc_count += len(data_cases)
    sections.append(_section("Data Validation Tests", "TC-DATA", data_cases))

    # ── E2E Tests (always) ────────────────────────────────────────────
    e2e_cases = _build_e2e_cases(feat_name, named_items, features)
    e2e_cases += _platform_e2e_extras(feat_name, platform)
    all_tc_count += len(e2e_cases)
    sections.append(_section("End-to-End Tests", "TC-E2E", e2e_cases))

    # ── Workflow / Business Logic Tests (always — NEW) ────────────────
    wf_cases = _build_workflow_cases(feat_name, named_items, features)
    all_tc_count += len(wf_cases)
    sections.append(_section("Workflow / Business Logic Tests", "TC-WF", wf_cases))

    # ── Integration Tests (always — NEW) ──────────────────────────────
    int_cases = _build_integration_cases(feat_name, named_items, features)
    all_tc_count += len(int_cases)
    sections.append(_section("Integration Tests", "TC-INT", int_cases))

    # ── Database / Data Integrity Tests (always — NEW) ────────────────
    db_cases = _build_database_cases(feat_name, features)
    all_tc_count += len(db_cases)
    sections.append(_section("Database / Data Integrity Tests", "TC-DB", db_cases))

    # ── Regression (always) ───────────────────────────────────────────
    reg_cases = _build_regression_cases(feat_name, features)
    all_tc_count += len(reg_cases)
    sections.append(_section("Regression Tests", "TC-REG", reg_cases))

    # ── Mobile (always) ───────────────────────────────────────────────
    mob_cases = _build_mobile_cases(feat_name)
    mob_cases += _platform_mobile_extras(feat_name, platform)
    all_tc_count += len(mob_cases)
    sections.append(_section("Mobile / Responsive Tests", "TC-MOB", mob_cases))

    # ── Accessibility (always — NEW) ──────────────────────────────────
    acc_cases = _build_accessibility_cases(feat_name, features)
    all_tc_count += len(acc_cases)
    sections.append(_section("Accessibility Tests", "TC-ACC", acc_cases))

    # ── Gaps Analysis ─────────────────────────────────────────────────
    gaps = _detect_gaps(full_text, features, named_items)
    gaps_section = _build_gaps_section(gaps)

    # ── Closing ───────────────────────────────────────────────────────
    closing = (
        f"\n---\n\n"
        f"✅ **Summary:** Generated **{all_tc_count} test cases** across "
        f"**{len(sections)} categories** for complete project coverage.\n\n"
        f"⚠️ **{len(gaps)} gaps detected** — requirements that need clarification "
        f"before testing can begin.\n\n"
        f"💬 *Want me to dive deeper into any category, add edge cases, or "
        f"write detailed step-by-step test scripts? Just ask!*"
    )

    full_response = opening + "\n\n" + "\n\n".join(sections) + "\n\n" + gaps_section + closing

    return {
        "answer": full_response,
        "stats": {
            "test_cases": all_tc_count,
            "gaps": len(gaps),
            "word_count": len(full_response.split()),
            "categories": len(sections),
            "platform": platform_label,
        }
    }


# ── Platform-specific bonus cases ────────────────────────────────────

def _platform_ui_extras(feat: str, platform: str) -> list:
    """Extra UI cases based on the platform type."""
    cases = []
    if platform in ("mobile_android", "mobile_ios", "mobile_both", "cross_platform"):
        cases += [
            {"title": f"Verify {feat} touch gesture interactions (swipe, pinch, long-press)",
             "priority": "🔴 CRITICAL",
             "desc": "Test all touch gestures. Validate swipe to delete, pinch to zoom, long-press context menus.",
             "steps": "1. Swipe items. 2. Pinch zoom images/maps. 3. Long-press for context actions.",
             "expected": "All gestures respond correctly. No accidental triggers on adjacent elements."},
            {"title": f"Verify {feat} adapts to device orientation changes",
             "priority": "🟠 HIGH",
             "desc": "Rotate device between portrait and landscape. Verify layout adjusts without data loss.",
             "expected": "Layout adapts gracefully. Form inputs retain values. No content truncation."},
            {"title": f"Test {feat} with on-screen keyboard interaction",
             "priority": "🟠 HIGH",
             "desc": "Tap input fields. Verify keyboard appears, input not obscured, and dismiss works.",
             "expected": "Keyboard pushes content up. Input fields visible. Tapping outside dismisses keyboard."},
            {"title": f"Test {feat} push notification interaction",
             "priority": "🟡 MEDIUM",
             "desc": "Trigger notifications. Tap to open. Verify deep-link navigates to correct screen.",
             "expected": "Tapping notification opens the correct screen with correct context."},
        ]
    if platform == "mobile_android":
        cases += [
            {"title": f"Test {feat} with Android back button / gesture navigation",
             "priority": "🔴 CRITICAL",
             "desc": "Press hardware/gesture back at each screen. Verify correct back-stack behavior.",
             "expected": "Back navigates to previous screen. No unexpected exits or stuck states."},
            {"title": f"Verify {feat} behavior when Android app is killed and restored",
             "priority": "🟠 HIGH",
             "desc": "Open feature, kill app from recents, reopen. Verify state restoration.",
             "expected": "App restores to previous state or shows graceful re-entry."},
        ]
    if platform == "mobile_ios":
        cases += [
            {"title": f"Test {feat} with iOS swipe-back navigation gesture",
             "priority": "🔴 CRITICAL",
             "desc": "Swipe from left edge to go back. Verify animation and state consistency.",
             "expected": "Smooth transition. No half-rendered screens or data loss."},
            {"title": f"Verify {feat} works with iOS Dynamic Type (text size settings)",
             "priority": "🟠 HIGH",
             "desc": "Change system text size in iOS Settings. Verify UI adapts without truncation.",
             "expected": "Text scales properly. No overlapping elements or cut-off labels."},
        ]
    if platform == "desktop":
        cases += [
            {"title": f"Test {feat} with multiple window panes and resizing",
             "priority": "🟠 HIGH",
             "desc": "Resize window to various sizes. Snap to half-screen. Multi-monitor placement.",
             "expected": "Layout adapts. No content overflow. All controls remain accessible."},
            {"title": f"Verify {feat} keyboard shortcuts and hotkeys",
             "priority": "🟡 MEDIUM",
             "desc": "Test Ctrl+S, Ctrl+Z, Ctrl+C/V, Escape, Enter and custom hotkeys.",
             "expected": "All shortcuts work as documented. No conflicts with OS shortcuts."},
            {"title": f"Test {feat} system tray / taskbar integration",
             "priority": "🟢 LOW",
             "desc": "Minimize to tray. Right-click tray icon. Verify quick actions and restore.",
             "expected": "Tray icon present. Context menu works. Double-click restores window."},
        ]
    if platform == "api_only":
        cases += [
            {"title": f"Test {feat} API rate limiting and throttling",
             "priority": "🔴 CRITICAL",
             "desc": "Send requests beyond rate limit. Verify 429 status and Retry-After header.",
             "expected": "429 Too Many Requests returned with appropriate rate limit headers."},
            {"title": f"Test {feat} API versioning and backwards compatibility",
             "priority": "🟠 HIGH",
             "desc": "Call v1 and v2 endpoints. Verify old clients still work with new API.",
             "expected": "Both versions return correct responses. No breaking changes in v1."},
            {"title": f"Test {feat} API webhook delivery and retry logic",
             "priority": "🟠 HIGH",
             "desc": "Trigger webhook event. Simulate endpoint failure. Verify retry mechanism.",
             "expected": "Webhook retries with exponential backoff. Events delivered eventually."},
        ]
    if platform in ("web",):
        cases += [
            {"title": f"Test {feat} browser tab/window sync behavior",
             "priority": "🟡 MEDIUM",
             "desc": "Open feature in two tabs. Make changes in one. Verify sync or conflict handling.",
             "expected": "Changes sync via WebSocket/polling or user is warned of stale data."},
            {"title": f"Verify {feat} works with browser extensions (ad-blockers, password managers)",
             "priority": "🟢 LOW",
             "desc": "Enable popular extensions. Verify no layout breaks or blocked functionality.",
             "expected": "Feature works normally with common browser extensions enabled."},
        ]
    if platform == "cross_platform":
        cases += [
            {"title": f"Verify {feat} data sync between mobile and web platforms",
             "priority": "🔴 CRITICAL",
             "desc": "Make change on mobile. Verify it appears on web and vice versa.",
             "expected": "Data syncs within seconds across all platforms. No conflicts."},
            {"title": f"Test {feat} consistent UX across platforms (web, iOS, Android)",
             "priority": "🟠 HIGH",
             "desc": "Compare feature flow on each platform. Verify same functionality and similar UX.",
             "expected": "Core features identical. Platform-specific affordances (gestures, nav) respected."},
        ]
    return cases

def _platform_mobile_extras(feat: str, platform: str) -> list:
    """Extra mobile-specific cases based on platform."""
    cases = []
    if platform in ("mobile_android", "mobile_ios", "mobile_both", "cross_platform"):
        cases += [
            {"title": f"Test {feat} behavior on low-end devices (2GB RAM, slow CPU)",
             "priority": "🟠 HIGH",
             "desc": "Run on budget device or emulator with throttled resources.",
             "expected": "App remains functional. No crashes. Acceptable load times (<3s)."},
            {"title": f"Test {feat} with intermittent network (3G / offline toggle)",
             "priority": "🔴 CRITICAL",
             "desc": "Switch between WiFi, 3G, and airplane mode while using feature.",
             "expected": "Graceful offline handling. Queued actions sync when back online."},
            {"title": f"Test {feat} battery consumption and background behavior",
             "priority": "🟡 MEDIUM",
             "desc": "Monitor battery usage during feature use. Background the app for 10 min.",
             "expected": "No excessive battery drain. Background processes minimal."},
            {"title": f"Test {feat} with app permissions denied (camera, location, storage)",
             "priority": "🟠 HIGH",
             "desc": "Deny each permission. Verify graceful fallback and re-prompt logic.",
             "expected": "Clear message explaining why permission is needed. No crash on denial."},
        ]
    if platform == "mobile_android":
        cases += [
            {"title": f"Test {feat} on multiple Android API levels (API 26, 30, 33, 34)",
             "priority": "🟠 HIGH",
             "desc": "Run on emulators for each API level. Verify feature works correctly.",
             "expected": "No crashes or missing features on any supported API level."},
        ]
    if platform == "mobile_ios":
        cases += [
            {"title": f"Test {feat} on multiple iOS versions (iOS 15, 16, 17)",
             "priority": "🟠 HIGH",
             "desc": "Run on simulators for each iOS version. Verify feature works correctly.",
             "expected": "No crashes or layout issues on any supported iOS version."},
        ]
    return cases


def _platform_e2e_extras(feat: str, platform: str) -> list:
    """Extra E2E cases based on platform."""
    cases = []
    if platform in ("mobile_android", "mobile_ios", "mobile_both"):
        cases += [
            {"title": f"E2E: {feat} complete flow from app install to first use",
             "priority": "🔴 CRITICAL",
             "desc": "Fresh install → onboarding → signup → first feature use → result verification.",
             "expected": "Entire onboarding-to-core-feature flow works without errors."},
            {"title": f"E2E: {feat} app update without data loss",
             "priority": "🟠 HIGH",
             "desc": "Use feature with data. Update app. Verify all user data persists.",
             "expected": "All local and synced data intact after app update."},
        ]
    if platform in ("web",):
        cases += [
            {"title": f"E2E: {feat} full flow across browser session restart",
             "priority": "🟠 HIGH",
             "desc": "Use feature, close browser, reopen. Verify session/data persistence via cookies/localStorage.",
             "expected": "User session restored. Draft data preserved where applicable."},
        ]
    if platform == "desktop":
        cases += [
            {"title": f"E2E: {feat} flow after OS restart and auto-launch",
             "priority": "🟡 MEDIUM",
             "desc": "Enable auto-start. Restart OS. Verify app launches and restores state.",
             "expected": "App auto-launches. Previous state restored. No login re-prompt if 'Remember Me'."},
        ]
    return cases


def _section(title: str, prefix: str, cases: list) -> str:
    lines = [f"## {TC_CATEGORIES.get(prefix.lower().split('-')[1] if '-' in prefix else prefix, (prefix, f'## {title}'))[1]}\n"]
    for i, case in enumerate(cases, 1):
        tc_id  = f"{prefix}-{i:03d}"
        lines.append(f"**{tc_id}: {case['title']}**")
        lines.append(f"- **Priority:** {case['priority']}")
        lines.append(f"- **Description:** {case['desc']}")
        if case.get('steps'):
            lines.append(f"- **Steps:** {case['steps']}")
        if case.get('expected'):
            lines.append(f"- **Expected:** {case['expected']}")
        lines.append("")
    return "\n".join(lines)


def _build_ui_cases(feat: str, named: list, f: dict) -> list:
    cases = [
        {
            "title": f"Verify {feat} renders correctly on all supported browsers",
            "priority": "🟠 HIGH",
            "desc": "Open in Chrome, Firefox, Safari, Edge. Verify layout, fonts, and interactive elements.",
            "steps": "1. Open feature in each browser. 2. Check layout. 3. Interact with all controls.",
            "expected": "Consistent UI across all browsers with no visual regressions."
        },
        {
            "title": f"Validate all form fields on {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Test required fields, field length limits, special characters, and inline validation messages.",
            "steps": "1. Leave required fields empty → submit. 2. Enter invalid data. 3. Verify error messages.",
            "expected": "Clear validation errors shown. Form does not submit with invalid data."
        },
        {
            "title": f"Test success and error state UI feedback for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Verify success toasts/modals and error states display correctly.",
            "expected": "Success: green feedback message. Error: red/amber message with actionable info."
        },
        {
            "title": f"Verify loading states and skeleton screens for {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Check that loading spinners or skeletons show during async operations.",
            "expected": "No blank screens or layout shift during data loading."
        },
        {
            "title": f"Test keyboard navigation and focus management on {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Tab through all interactive elements. Verify logical focus order and visible focus indicators.",
            "expected": "All actions accessible via keyboard. No focus traps."
        },
        {
            "title": f"Verify empty state UI when no data exists for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Load the page with no data. Verify a helpful empty state message is shown, not a blank page.",
            "steps": "1. Clear all data. 2. Navigate to feature page. 3. Check for empty state illustration/text.",
            "expected": "Friendly empty state with call-to-action shown."
        },
        {
            "title": f"Test tooltip and popover positions on {feat}",
            "priority": "🟢 LOW",
            "desc": "Hover/click info icons. Verify tooltips do not overflow or clip outside viewport.",
            "expected": "Tooltips render within viewport bounds and disappear on mouse-out."
        },
        {
            "title": f"Verify dark mode / theme toggle for {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Toggle dark/light mode. Verify all colors, contrasts, and icons update correctly.",
            "expected": "No unreadable text, missing icons, or broken contrasts in either theme."
        },
        {
            "title": f"Test {feat} pagination and infinite scroll UX",
            "priority": "🟠 HIGH",
            "desc": "Navigate through multiple pages. Verify page indicators, disabled states, and scroll behavior.",
            "steps": "1. Load page with 100+ items. 2. Navigate pages. 3. Verify counts and button states.",
            "expected": "Smooth pagination. Correct item counts. Disabled buttons at boundaries."
        },
        {
            "title": f"Verify modal/dialog open-close lifecycle on {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Open modal. Press Escape, click outside, click close. Verify proper cleanup.",
            "expected": "Modal closes on all dismiss actions. No stale overlays or scroll locks."
        },
    ]
    if f["has_payment"]:
        cases.append({
            "title": "Verify payment form field masking and security indicators",
            "priority": "🔴 CRITICAL",
            "desc": "Card number masked, CVV not readable, HTTPS padlock visible.",
            "expected": "Sensitive fields masked. No plain-text card data visible."
        })
    return cases


def _build_api_cases(feat: str, named: list, f: dict) -> list:
    cases = []
    if named:
        for item in named[:4]:
            cases.append({
                "title": f"Test: {item[:60]}",
                "priority": "🔴 CRITICAL",
                "desc": f"Validate request/response for: {item}",
                "steps": f"1. Send valid request. 2. Verify 200/201 response. 3. Check response schema.",
                "expected": "Correct HTTP status code and response body matching API schema."
            })
    cases += [
        {
            "title": f"Test {feat} API with missing required fields",
            "priority": "🔴 CRITICAL",
            "desc": "Send requests with each required field missing. Verify 422/400 error responses.",
            "expected": "HTTP 400/422 with descriptive error message for each missing field."
        },
        {
            "title": f"Test {feat} API with invalid data types",
            "priority": "🟠 HIGH",
            "desc": "Send strings where ints expected, null values, empty strings, negative numbers.",
            "expected": "API returns HTTP 400 with field-level validation errors."
        },
        {
            "title": f"Test {feat} API without authentication",
            "priority": "🔴 CRITICAL",
            "desc": "Send request without Authorization header.",
            "expected": "HTTP 401 Unauthorized. No data leaked in error response."
        },
        {
            "title": f"Test {feat} API with expired/invalid JWT token",
            "priority": "🔴 CRITICAL",
            "desc": "Use expired token, tampered token, and token for wrong user.",
            "expected": "HTTP 401 for expired/invalid, HTTP 403 for wrong user."
        },
        {
            "title": f"Test {feat} API pagination and filtering",
            "priority": "🟡 MEDIUM",
            "desc": "Test ?page=, ?limit=, ?filter= params. Verify boundary values.",
            "expected": "Correct page/limit applied. Totals match filtered results."
        },
        {
            "title": f"Test {feat} API response time under normal load",
            "priority": "🟡 MEDIUM",
            "desc": "Send 50 requests sequentially. Measure average response time.",
            "expected": "95th percentile response time < 500ms."
        },
        {
            "title": f"Test {feat} API CORS headers",
            "priority": "🟠 HIGH",
            "desc": "Send preflight OPTIONS request from different origins. Check CORS headers.",
            "steps": "1. Send OPTIONS with Origin header. 2. Verify Access-Control-Allow-Origin. 3. Check allowed methods.",
            "expected": "Correct CORS headers for allowed origins. Blocked for unauthorized origins."
        },
        {
            "title": f"Test {feat} API request body size limits",
            "priority": "🟡 MEDIUM",
            "desc": "Send request with oversized JSON body (10MB+). Verify rejection.",
            "expected": "HTTP 413 Payload Too Large or HTTP 400 with size limit message."
        },
        {
            "title": f"Test {feat} API versioning and backward compatibility",
            "priority": "🟠 HIGH",
            "desc": "Call old API version endpoints. Verify they still work or return proper deprecation notice.",
            "expected": "Old endpoints return correct responses or HTTP 410 Gone with migration guide."
        },
        {
            "title": f"Test {feat} API error response format consistency",
            "priority": "🟠 HIGH",
            "desc": "Trigger different error scenarios (400, 401, 403, 404, 422, 500). Verify uniform error schema.",
            "expected": "All errors follow { error: string, code: number, details: [] } schema."
        },
    ]
    return cases


def _build_security_cases(feat: str, named: list, f: dict) -> list:
    return [
        {
            "title": f"SQL Injection test on {feat} input fields",
            "priority": "🔴 CRITICAL",
            "desc": "Inject: ' OR 1=1--, '; DROP TABLE users;--, etc. in all input fields.",
            "expected": "No SQL errors exposed. Inputs sanitized. HTTP 400 or graceful rejection."
        },
        {
            "title": f"Cross-Site Scripting (XSS) test on {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Inject: <script>alert('xss')</script> in text inputs, URL params.",
            "expected": "Script not executed. Input escaped in response/DB."
        },
        {
            "title": f"CSRF protection verification for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Submit state-changing requests without CSRF token.",
            "expected": "Request rejected with HTTP 403."
        },
        {
            "title": f"Brute force protection on {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Make 20+ rapid requests to find rate limiting.",
            "expected": "HTTP 429 Too Many Requests after threshold. Account lockout where applicable."
        },
        {
            "title": f"Sensitive data exposure check for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Inspect API responses, logs, and error messages for PII, passwords, or tokens.",
            "expected": "No passwords, full card numbers, or secrets in responses/logs."
        },
        {
            "title": f"Insecure Direct Object Reference (IDOR) test for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Modify resource IDs in requests to access other users' data.",
            "expected": "HTTP 403 Forbidden. No unauthorized cross-user data access."
        },
        {
            "title": f"HTTPS / TLS enforcement for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Access feature over HTTP. Verify redirect to HTTPS.",
            "expected": "All HTTP requests redirected to HTTPS. HSTS header present."
        },
        {
            "title": f"Input length and boundary security tests for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Send 10,000-character strings, null bytes, and Unicode in all fields.",
            "expected": "Graceful rejection, no crashes, no buffer overflow behavior."
        },
        {
            "title": f"Server-Side Request Forgery (SSRF) test for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "If feature accepts URLs, attempt to point to internal services (localhost, 169.254.169.254).",
            "expected": "Internal addresses blocked. Only whitelisted external URLs allowed."
        },
        {
            "title": f"Mass assignment / over-posting test for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Send extra fields (isAdmin:true, role:superuser) in POST body.",
            "expected": "Extra fields ignored. No privilege escalation possible."
        },
    ]


def _build_perf_cases(feat: str, f: dict) -> list:
    return [
        {
            "title": f"Load test {feat} with 100 concurrent users",
            "priority": "🟠 HIGH",
            "desc": "Simulate 100 concurrent users performing the main action.",
            "expected": "Response time < 2s. No HTTP 5xx errors. No data corruption."
        },
        {
            "title": f"Stress test {feat} — find breaking point",
            "priority": "🟡 MEDIUM",
            "desc": "Ramp from 100 → 1000 concurrent users. Find failure threshold.",
            "expected": "Graceful degradation. Errors returned cleanly at limit, no crashes."
        },
        {
            "title": f"Measure {feat} response time at baseline (single user)",
            "priority": "🟡 MEDIUM",
            "desc": "10 sequential requests, record min/max/avg.",
            "expected": "Average response < 300ms. 99th percentile < 800ms."
        },
        {
            "title": f"Test {feat} performance after cache invalidation",
            "priority": "🟡 MEDIUM",
            "desc": "Clear cache, hit endpoint, measure cold-start response time.",
            "expected": "Cold start < 1.5x warm start. Cache rebuilds correctly."
        },
        {
            "title": f"Spike test {feat} — sudden traffic burst",
            "priority": "🟠 HIGH",
            "desc": "Jump from 10 → 500 concurrent users instantly. Measure recovery time.",
            "expected": "Server recovers within 10s. No permanent degradation after spike."
        },
        {
            "title": f"Memory leak test for {feat} over extended use",
            "priority": "🟠 HIGH",
            "desc": "Run 1,000 requests over 30 minutes. Monitor server memory consumption.",
            "expected": "Memory usage stable. No continuous growth indicating leaks."
        },
        {
            "title": f"Database query performance for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Profile SQL queries. Check for N+1 queries and missing indexes.",
            "steps": "1. Enable query logging. 2. Exercise main flow. 3. Analyze query count and duration.",
            "expected": "No N+1 queries. All queries < 100ms. Proper indexes in use."
        },
        {
            "title": f"CDN and static asset caching for {feat}",
            "priority": "🟢 LOW",
            "desc": "Verify static assets (JS, CSS, images) served with proper cache headers.",
            "expected": "Cache-Control headers set. Assets load from CDN/browser cache on repeat visits."
        },
    ]


def _build_data_validation_cases(feat: str, f: dict) -> list:
    """Data Validation tests — covers file uploads and input data integrity."""
    cases = [
        {
            "title": f"Upload valid file types to {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Upload each allowed file type (.pdf, .jpg, .png, .docx) within size limit.",
            "expected": "Files uploaded successfully. Correct MIME type stored."
        },
        {
            "title": f"Upload file exceeding size limit to {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Upload a file exceeding the defined max size.",
            "expected": "HTTP 413 or clear error: 'File too large'. No partial storage."
        },
        {
            "title": f"Upload disallowed file types to {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Upload .exe, .sh, .php, .bat files.",
            "expected": "Rejected with HTTP 400. Error message shows allowed types."
        },
        {
            "title": f"Validate email format for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Test with: valid@email.com, missing@, @domain, unicode@email.com, spaces in email.",
            "expected": "Only valid email formats accepted. Clear error for invalid formats."
        },
        {
            "title": f"Validate numeric boundaries for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Test with 0, -1, MAX_INT, MAX_INT+1, decimal values, and NaN.",
            "expected": "Values within range accepted. Out-of-range values rejected with clear errors."
        },
        {
            "title": f"Validate date and time inputs for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Test with past dates, future dates, Feb 29 on non-leap year, year 9999, epoch 0.",
            "expected": "Valid dates accepted. Invalid/out-of-range dates rejected."
        },
        {
            "title": f"Validate required vs optional fields for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Submit form with each required field missing one at a time. Submit with only required fields.",
            "expected": "Missing required fields show validation errors. Optional fields can be blank."
        },
        {
            "title": f"Test special character handling for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Enter emoji 🎉, HTML tags, SQL characters, zero-width spaces, RTL text.",
            "expected": "Special chars handled gracefully. No rendering or storage issues."
        },
    ]
    return cases


def _build_e2e_cases(feat: str, named: list, f: dict) -> list:
    cases = [
        {
            "title": f"Happy path: complete {feat} flow from start to finish",
            "priority": "🔴 CRITICAL",
            "desc": f"Execute the primary user journey through {feat} with valid data.",
            "steps": "1. Start flow. 2. Complete each step with valid inputs. 3. Verify final state.",
            "expected": "Flow completes successfully. Final state matches expected outcome."
        },
        {
            "title": f"Test {feat} flow interrupted mid-way and resumed",
            "priority": "🟠 HIGH",
            "desc": "Start the flow, navigate away, return and continue.",
            "expected": "Progress preserved where applicable. No duplicate submissions."
        },
        {
            "title": f"Test {feat} with network interruption mid-flow",
            "priority": "🟠 HIGH",
            "desc": "Simulate network disconnect during a critical operation.",
            "expected": "Error shown gracefully. No partial/corrupted data saved."
        },
        {
            "title": f"Test concurrent sessions for {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Two users perform same action simultaneously.",
            "expected": "No race conditions. Both operations complete correctly."
        },
        {
            "title": f"Cross-browser E2E flow for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Run the complete user flow in Chrome, Firefox, and Safari.",
            "steps": "1. Execute full happy path in each browser. 2. Compare results.",
            "expected": "Identical behavior and outcomes across all browsers."
        },
        {
            "title": f"Test {feat} E2E with slow network (3G simulation)",
            "priority": "🟡 MEDIUM",
            "desc": "Throttle network to 3G speed. Complete the entire flow.",
            "expected": "Flow completes without timeout. Loading states show correctly."
        },
        {
            "title": f"Test {feat} E2E with different user roles",
            "priority": "🔴 CRITICAL",
            "desc": "Execute flow as admin, regular user, and guest. Verify permissions at each step.",
            "steps": "1. Login as admin → complete flow. 2. Login as user → verify limited access. 3. Try as guest.",
            "expected": "Each role sees only their permitted features. Unauthorized steps blocked."
        },
        {
            "title": f"Test {feat} E2E data persistence after browser refresh",
            "priority": "🟠 HIGH",
            "desc": "Complete half the flow, refresh browser, verify state is retained or properly restarted.",
            "expected": "Saved data persists. Unsaved data prompts confirmation before loss."
        },
        {
            "title": f"Test {feat} complete flow with maximum data volume",
            "priority": "🟡 MEDIUM",
            "desc": "Fill all fields to maximum length. Upload maximum files. Add maximum items to lists.",
            "expected": "Flow handles maximum data without errors. UI remains responsive."
        },
    ]
    if f["has_payment"]:
        cases.append({
            "title": "Complete payment flow with valid and declined cards",
            "priority": "🔴 CRITICAL",
            "desc": "Use test card (4242...) for success, 4000...0002 for decline.",
            "expected": "Success: order created, email sent. Decline: clear error, no charge."
        })
    return cases


def _build_workflow_cases(feat: str, named: list, f: dict) -> list:
    """Workflow / Business Logic test cases — verify multi-step processes and state transitions."""
    cases = [
        {
            "title": f"Verify complete business workflow for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": f"Walk through the entire business process: initiate → process → review → approve → complete.",
            "steps": "1. Create item. 2. Submit for processing. 3. Review output. 4. Approve/Reject. 5. Verify final state.",
            "expected": "Each stage transitions correctly. Status updates at every step."
        },
        {
            "title": f"Test state machine transitions for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Verify all valid state transitions (e.g., draft→pending→approved→active→archived).",
            "steps": "1. Move through each valid state. 2. Attempt invalid transitions (archived→draft).",
            "expected": "Valid transitions succeed. Invalid transitions return error with current state info."
        },
        {
            "title": f"Test approval/rejection workflow for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Submit item for approval. Test approve, reject, and request-changes paths.",
            "expected": "Approval updates status + notifies submitter. Rejection includes reason. Changes go back to draft."
        },
        {
            "title": f"Test multi-user handoff workflow for {feat}",
            "priority": "🟠 HIGH",
            "desc": "User A creates → User B reviews → User C approves. Verify permissions at each stage.",
            "expected": "Each user only sees their permitted actions. Handoff transitions are logged."
        },
        {
            "title": f"Test workflow timeout and escalation for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Leave a workflow step pending beyond SLA timeout. Verify escalation behavior.",
            "expected": "Overdue items escalated or auto-transitioned. Notifications sent to relevant parties."
        },
        {
            "title": f"Test parallel workflow branches for {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "If workflow has parallel steps (e.g., legal review + finance review), complete them in different orders.",
            "expected": "Parallel branches complete independently. Main flow resumes when all branches done."
        },
        {
            "title": f"Test workflow rollback / undo for {feat}",
            "priority": "🟠 HIGH",
            "desc": "After completing a workflow step, attempt to rollback to previous state.",
            "expected": "Rollback restores previous state. Audit trail records the rollback."
        },
        {
            "title": f"Test conditional workflow branching for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Verify workflow takes different paths based on input data (e.g., amount > $1000 → needs manager approval).",
            "expected": "Correct branch selected based on conditions. All paths lead to valid outcomes."
        },
        {
            "title": f"Test workflow with missing intermediate data for {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Skip an optional step in workflow. Verify remaining steps handle the missing data.",
            "expected": "Workflow continues with defaults or prompts for missing data at next step."
        },
        {
            "title": f"Test duplicate workflow submission prevention for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Submit the same workflow request twice rapidly. Verify idempotency.",
            "expected": "Only one workflow instance created. Second submission returns existing instance or error."
        },
    ]
    return cases


def _build_integration_cases(feat: str, named: list, f: dict) -> list:
    """Integration test cases — verify connections between modules, services, and third-party systems."""
    cases = [
        {
            "title": f"Test {feat} frontend-to-backend data flow",
            "priority": "🔴 CRITICAL",
            "desc": "Submit data from UI → verify it arrives at API correctly → verify DB storage.",
            "steps": "1. Fill form and submit. 2. Check API received correct payload. 3. Verify data in database.",
            "expected": "Data flows correctly through all layers without transformation errors."
        },
        {
            "title": f"Test {feat} integration with authentication service",
            "priority": "🔴 CRITICAL",
            "desc": "Verify feature works with SSO/OAuth provider. Test token refresh during operation.",
            "expected": "Auth tokens validated. Expired tokens trigger refresh. Unauthenticated requests blocked."
        },
        {
            "title": f"Test {feat} integration with notification service",
            "priority": "🟠 HIGH",
            "desc": "Trigger notification events. Verify emails/push notifications delivered correctly.",
            "expected": "Notifications sent with correct content. Templates render properly. Unsubscribe works."
        },
        {
            "title": f"Test {feat} integration with third-party APIs",
            "priority": "🟠 HIGH",
            "desc": "Verify external API calls handle success, timeout, and error responses.",
            "expected": "Success: data processed. Timeout: retry with backoff. Error: graceful fallback."
        },
        {
            "title": f"Test {feat} integration when dependent service is down",
            "priority": "🔴 CRITICAL",
            "desc": "Simulate downstream service failure. Verify graceful degradation.",
            "expected": "Feature shows helpful error or fallback behavior. No cascading failures. Circuit breaker activates."
        },
        {
            "title": f"Test {feat} data consistency across microservices",
            "priority": "🟠 HIGH",
            "desc": "Perform operation that touches multiple services. Verify data is consistent everywhere.",
            "expected": "All services have consistent data. Eventual consistency resolves within SLA."
        },
        {
            "title": f"Test {feat} webhook delivery and retry",
            "priority": "🟡 MEDIUM",
            "desc": "Configure webhook endpoint. Trigger event. Simulate webhook failure and verify retry.",
            "expected": "Webhook delivered on first attempt. Failed webhooks retried with exponential backoff."
        },
        {
            "title": f"Test {feat} file storage integration",
            "priority": "🟠 HIGH",
            "desc": "Upload file through feature → verify stored in S3/blob storage → verify retrieval URL works.",
            "expected": "File stored correctly. Download URL resolves. Permissions enforced."
        },
    ]
    return cases


def _build_database_cases(feat: str, f: dict) -> list:
    """Database / Data Integrity test cases."""
    cases = [
        {
            "title": f"Verify CRUD operations data integrity for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Create → Read → Update → Delete a record. Verify DB state at each step.",
            "steps": "1. Create record, verify in DB. 2. Read and match. 3. Update and verify. 4. Delete and confirm gone.",
            "expected": "Each operation correctly reflected in database. No stale or orphan data."
        },
        {
            "title": f"Test foreign key constraint enforcement for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Delete a parent record that has child records. Try creating child with invalid parent ID.",
            "expected": "Cascade delete or restrict as configured. Invalid FK references rejected."
        },
        {
            "title": f"Test unique constraint violations for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Insert duplicate values in unique fields (email, username, order_id).",
            "expected": "HTTP 409 Conflict or clear uniqueness error. No duplicate records created."
        },
        {
            "title": f"Test concurrent database writes for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Two users update the same record simultaneously. Verify conflict resolution.",
            "expected": "Optimistic locking prevents data loss. Last-write-wins or merge conflict shown."
        },
        {
            "title": f"Test database transaction rollback for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Trigger an error mid-transaction (multi-table write). Verify complete rollback.",
            "expected": "No partial writes. All-or-nothing transaction behavior. DB in consistent state."
        },
        {
            "title": f"Test database migration compatibility for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Run migration scripts on existing data. Verify no data loss or corruption.",
            "expected": "All existing data preserved. New columns have correct defaults. Indexes applied."
        },
        {
            "title": f"Test soft-delete vs hard-delete behavior for {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Delete a record. Verify it is soft-deleted (still in DB with deleted_at) or hard-deleted.",
            "expected": "Soft-deleted records filtered from queries but recoverable. Hard-deleted records gone permanently."
        },
        {
            "title": f"Test database query with large dataset for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Insert 100,000 records. Verify queries perform within acceptable time.",
            "expected": "List queries < 500ms with pagination. Search queries < 1s with proper indexes."
        },
    ]
    return cases


def _build_regression_cases(feat: str, f: dict) -> list:
    return [
        {
            "title": f"Verify {feat} does not break existing related features",
            "priority": "🔴 CRITICAL",
            "desc": "Run smoke tests on features that share data or UI with this feature.",
            "expected": "All adjacent features continue to function as before."
        },
        {
            "title": f"Re-run all previously failed tests for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Execute the full list of bugs that were fixed in this module.",
            "expected": "All previously failed tests now pass. No regressions."
        },
        {
            "title": f"Database integrity after {feat} operations",
            "priority": "🟠 HIGH",
            "desc": "After create/update/delete operations, check DB consistency.",
            "expected": "No orphaned records. Foreign key constraints satisfied."
        },
        {
            "title": f"Verify backward compatibility of {feat} APIs",
            "priority": "🟠 HIGH",
            "desc": "Call API endpoints with old request format. Verify they still work or return deprecation notice.",
            "expected": "Old clients not broken. Deprecation warnings included in response headers."
        },
        {
            "title": f"Test {feat} after dependency version upgrade",
            "priority": "🟡 MEDIUM",
            "desc": "After upgrading a major dependency, re-run full test suite for this feature.",
            "expected": "All tests pass. No behavioral changes unless intentional."
        },
        {
            "title": f"Cross-feature regression: verify side effects of {feat}",
            "priority": "🟠 HIGH",
            "desc": "After modifying this feature, test shared components (nav, sidebar, notifications, search).",
            "expected": "Shared components unaffected. No visual or functional regressions."
        },
    ]


def _build_mobile_cases(feat: str) -> list:
    return [
        {
            "title": f"Test {feat} on mobile viewport (375px width)",
            "priority": "🟠 HIGH",
            "desc": "Resize to 375px. Verify no horizontal scroll, readable text, tappable buttons.",
            "expected": "Mobile layout renders correctly. All actions accessible without zoom."
        },
        {
            "title": f"Test {feat} touch interactions on tablet (768px)",
            "priority": "🟡 MEDIUM",
            "desc": "Simulate touch events. Verify tap targets >= 44px.",
            "expected": "All touch targets accessible. No hover-only interactions."
        },
        {
            "title": f"Test {feat} on iOS Safari and Android Chrome",
            "priority": "🟡 MEDIUM",
            "desc": "Test on real or emulated iOS/Android browsers.",
            "expected": "No Safari-specific rendering bugs. Date inputs work on both platforms."
        },
        {
            "title": f"Test {feat} landscape vs portrait orientation",
            "priority": "🟡 MEDIUM",
            "desc": "Switch between landscape and portrait on mobile/tablet. Verify layout adapts.",
            "expected": "Layout adjusts correctly. No content cut off or overlapping."
        },
        {
            "title": f"Test {feat} with on-screen keyboard interactions",
            "priority": "🟠 HIGH",
            "desc": "Tap input fields on mobile. Verify keyboard opens and form scrolls into view.",
            "expected": "Input fields visible above keyboard. No content hidden behind keyboard."
        },
        {
            "title": f"Test {feat} pull-to-refresh and swipe gestures",
            "priority": "🟢 LOW",
            "desc": "Pull down to refresh list. Swipe to delete/archive if applicable.",
            "expected": "Gestures work as expected. Visual feedback during gesture."
        },
    ]


def _build_accessibility_cases(feat: str, f: dict) -> list:
    """Accessibility (a11y) test cases — WCAG 2.1 AA compliance."""
    return [
        {
            "title": f"Screen reader compatibility for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Navigate the feature using NVDA/VoiceOver. Verify all content is announced correctly.",
            "steps": "1. Enable screen reader. 2. Navigate to feature. 3. Tab through all elements. 4. Verify announcements.",
            "expected": "All interactive elements have proper aria-labels. Content read in logical order."
        },
        {
            "title": f"Color contrast ratio check for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Verify all text meets WCAG 2.1 AA minimum contrast ratios (4.5:1 normal, 3:1 large text).",
            "expected": "All text passes contrast checks. No information conveyed by color alone."
        },
        {
            "title": f"Keyboard-only navigation for {feat}",
            "priority": "🔴 CRITICAL",
            "desc": "Complete the entire feature flow using only keyboard (Tab, Enter, Space, Escape, Arrow keys).",
            "expected": "All actions achievable without mouse. Focus visible at all times. No focus traps."
        },
        {
            "title": f"ARIA roles and landmarks for {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Inspect HTML for proper role attributes, aria-expanded, aria-live regions.",
            "expected": "Landmarks defined (main, nav, footer). Dynamic content uses aria-live for announcements."
        },
        {
            "title": f"Form label association for {feat}",
            "priority": "🟠 HIGH",
            "desc": "Verify all form inputs have associated <label> elements or aria-label attributes.",
            "expected": "Clicking any label focuses its input. Screen readers announce field purpose."
        },
        {
            "title": f"Alt text for images and icons on {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Check all <img> tags have alt attributes. Decorative images have alt=''.",
            "expected": "Informative images described. Decorative images hidden from assistive tech."
        },
        {
            "title": f"Focus management after dynamic content changes on {feat}",
            "priority": "🟠 HIGH",
            "desc": "After modal open, toast notification, or list update, verify focus moves to relevant element.",
            "expected": "Focus moves to new content. Returning from modal restores previous focus."
        },
        {
            "title": f"Text zoom to 200% for {feat}",
            "priority": "🟡 MEDIUM",
            "desc": "Zoom browser to 200%. Verify no content loss, overlap, or horizontal scrolling.",
            "expected": "All content readable and usable at 200% zoom. No horizontal scroll required."
        },
    ]


def _detect_gaps(text: str, features: dict, named: list) -> list:
    gaps = []
    lower = text.lower()

    # Always check for these common omissions
    if "error" not in lower and "fail" not in lower:
        gaps.append("⚠️ **Gap:** Error handling behavior not specified. What should happen when operations fail?")
    if not any(w in lower for w in ["session","timeout","expire","token expir"]):
        gaps.append("⚠️ **Gap:** Session timeout/expiry behavior not defined. What happens when a session expires mid-flow?")
    if not any(w in lower for w in ["permiss","role","admin","access level","unauthoriz"]):
        gaps.append("⚠️ **Gap:** Authorization/permission model not specified. Who can access this feature and at what level?")
    if features["has_api"] and "rate limit" not in lower and "throttle" not in lower:
        gaps.append("⚠️ **Gap:** API rate limiting not mentioned. Specify max requests per minute per user.")
    if features["has_payment"] and "refund" not in lower:
        gaps.append("⚠️ **Gap:** Refund/chargeback flow not specified. What is the refund policy and process?")
    if features["has_file"] and "size" not in lower and "limit" not in lower:
        gaps.append("⚠️ **Gap:** Max file size not specified. Define max upload size per file and per user.")
    if "mobile" not in lower and "responsive" not in lower and not features["is_api_only"]:
        gaps.append("⚠️ **Gap:** Mobile/responsive behavior not specified. Is this feature required to work on mobile devices?")
    if not any(w in lower for w in ["notification","email","sms","alert","webhook"]):
        gaps.append("⚠️ **Gap:** Notification behavior not specified. Should users receive emails/alerts on key actions?")
    if "concurr" not in lower and "simultan" not in lower:
        gaps.append("⚠️ **Gap:** Concurrent access behavior undefined. What happens when multiple users access the same resource simultaneously?")

    return gaps[:6]  # Cap at 6 most relevant gaps


def _build_gaps_section(gaps: list) -> str:
    if not gaps:
        return "## ✅ No Critical Gaps Detected\n\nRequirements appear comprehensive.\n\n"
    lines = ["## ⚠️ Requirement Gaps & Missing Specs\n"]
    lines.append("These items are **not covered in the provided spec** and need clarification before testing:\n")
    for g in gaps:
        lines.append(g)
    return "\n".join(lines) + "\n\n"


def _generate_chat_reply(message: str, history: list) -> str:
    lower = message.lower()

    if any(w in lower for w in ["more", "additional", "add", "edge case"]):
        return (
            "Sure! Here are some additional edge cases to consider:\n\n"
            "**TC-EDGE-001:** Test with maximum character limit in all fields\n"
            "- Try 255, 1000, and 10000 characters\n\n"
            "**TC-EDGE-002:** Test with special characters and Unicode\n"
            "- 🎉 emoji, Arabic/Hindi text, zero-width spaces, null bytes\n\n"
            "**TC-EDGE-003:** Test rapid repeated submissions\n"
            "- Click submit button 10 times in 1 second → only 1 submission should occur\n\n"
            "**TC-EDGE-004:** Test with browser back/forward navigation\n"
            "- Ensure state is consistent after navigation\n\n"
            "Want me to generate edge cases for a specific category?"
        )
    if any(w in lower for w in ["security", "sql", "xss", "injection", "hack"]):
        return (
            "🔒 **Security deep-dive:**\n\n"
            "Beyond the basics, here are advanced security tests:\n\n"
            "**TC-SEC-ADV-001:** Test for Server-Side Request Forgery (SSRF)\n"
            "- If any URL input exists, try pointing it to internal services (http://localhost, http://169.254.169.254)\n\n"
            "**TC-SEC-ADV-002:** Test XML External Entity (XXE) injection\n"
            "- If the app accepts XML, inject: `<!DOCTYPE foo [ <!ENTITY xxe SYSTEM 'file:///etc/passwd'> ]>`\n\n"
            "**TC-SEC-ADV-003:** Test for Mass Assignment\n"
            "- Send extra fields in POST body (isAdmin: true, role: 'superuser') and verify they're ignored\n\n"
            "**TC-SEC-ADV-004:** JWT Algorithm Confusion\n"
            "- Change JWT alg from RS256 to none or HS256 and resign\n\n"
            "Want a full OWASP Top 10 checklist for this feature?"
        )
    if any(w in lower for w in ["performance", "load", "speed", "slow"]):
        return (
            "⚡ **Performance testing strategy:**\n\n"
            "Here's a structured approach:\n\n"
            "**1. Baseline Test:** Single user, measure response time for 10 requests → should be < 300ms\n\n"
            "**2. Load Test:** 50-100 concurrent users for 5 minutes → 95th percentile < 1s, 0% error rate\n\n"
            "**3. Stress Test:** Ramp from 100 → 500 → 1000 users → find the breaking point\n\n"
            "**4. Spike Test:** Sudden jump from 10 → 500 users → verify auto-scaling kicks in\n\n"
            "**Tools to use:** k6, Apache JMeter, or Locust\n\n"
            "**Example k6 script:**\n"
            "```js\nimport http from 'k6/http';\nexport let options = { vus: 100, duration: '5m' };\nexport default function() { http.get('https://yourapp.com/api/endpoint'); }\n```\n\n"
            "Want me to generate a full test plan document?"
        )
    if any(w in lower for w in ["step", "detailed", "script", "manual", "write"]):
        return (
            "📝 **Detailed test script example:**\n\n"
            "Here's a fully detailed manual test case:\n\n"
            "---\n"
            "**Test Case ID:** TC-UI-001\n"
            "**Title:** Verify form validation on submit\n"
            "**Preconditions:** User is on the form page, not logged in\n\n"
            "**Steps:**\n"
            "1. Navigate to the feature page\n"
            "2. Leave all fields empty\n"
            "3. Click 'Submit' button\n"
            "4. **Expected:** Red border on required fields, error messages below each field\n"
            "5. Fill in email field with invalid format (test@)\n"
            "6. Click Submit again\n"
            "7. **Expected:** Email validation error: 'Enter a valid email address'\n"
            "8. Fill all fields with valid data\n"
            "9. Click Submit\n"
            "10. **Expected:** Success message, user redirected to dashboard\n\n"
            "**Pass Criteria:** All 3 submission scenarios behave as described\n"
            "**Severity:** CRITICAL\n\n"
            "---\n\n"
            "Want me to write detailed scripts for all test cases?"
        )
    if any(w in lower for w in ["api", "endpoint", "rest", "postman", "curl"]):
        return (
            "🔌 **API test examples:**\n\n"
            "Here are ready-to-use test cases:\n\n"
            "**TC-API-001: Happy path**\n"
            "```\nPOST /api/endpoint\nAuthorization: Bearer <valid_token>\nContent-Type: application/json\n\n{ valid payload }\n\nExpected: 200/201 + correct response schema\n```\n\n"
            "**TC-API-002: Missing auth**\n"
            "```\nPOST /api/endpoint\n(no Authorization header)\n\nExpected: 401 Unauthorized\n```\n\n"
            "**TC-API-003: Invalid payload**\n"
            "```\nPOST /api/endpoint\n{ 'email': 'not-an-email', 'age': 'abc' }\n\nExpected: 422 Unprocessable Entity with field-level errors\n```\n\n"
            "Want me to generate a full Postman collection JSON?"
        )

    # Generic contextual reply
    return (
        f"Great follow-up! Based on what we've analyzed, here's more detail:\n\n"
        f"**On your question:** '{message[:80]}{'...' if len(message) > 80 else ''}'\n\n"
        f"The key testing principles here are:\n\n"
        f"1. **Test the happy path first** — make sure the intended use case works perfectly\n"
        f"2. **Test boundary conditions** — what happens at the edges of allowed values?\n"
        f"3. **Test failure scenarios** — every error path should be covered\n"
        f"4. **Test security assumptions** — never trust user input\n\n"
        f"For this specific area, I'd recommend focusing on:\n"
        f"- Input validation edge cases\n"
        f"- Error message clarity and consistency\n"
        f"- State management across user actions\n\n"
        f"💬 Ask me to generate specific test cases for any of these areas!"
    )


# ─── Endpoints ────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "name": "QA-Sentinel",
        "version": "1.0.0-demo",
        "description": "AI-powered QA Analysis Engine (Demo Mode — Full LLM optional)",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "mode": "demo",
        "model_loaded": True,
        "rag_available": True,
        "uptime": 1,
        "message": "QA-Sentinel demo server running. Full LLM mode available after training.",
        "projects_indexed": len(projects),
        "active_sessions": len(sessions),
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    session_id = req.session_id or str(uuid.uuid4())

    # Get any stored project context
    ctx = ""
    if req.project_id and req.project_id in projects:
        ctx = projects[req.project_id].get("text_content", "")

    result = generate_analysis(req.question, ctx, platform_type=req.platform_type)

    # Store in session
    history = sessions.get(session_id, [])
    history.append({"role": "user", "content": req.question})
    history.append({"role": "assistant", "content": result["answer"]})
    sessions[session_id] = history[-12:]  # Keep last 6 turns

    return AnalyzeResponse(
        answer=result["answer"],
        session_id=session_id,
        project_id=req.project_id,
        stats=result["stats"],
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())
    history = sessions.get(session_id, [])

    reply = _generate_chat_reply(req.message, history)

    history.append({"role": "user", "content": req.message})
    history.append({"role": "assistant", "content": reply})
    sessions[session_id] = history[-12:]

    return ChatResponse(
        reply=reply,
        session_id=session_id,
        history=[ChatMessage(role=m["role"], content=m["content"]) for m in history],
        turn_count=len([m for m in history if m["role"] == "user"]),
    )


@app.get("/api/chat/{session_id}/history")
async def chat_history(session_id: str):
    history = sessions.get(session_id, [])
    return {
        "session_id": session_id,
        "messages": history,
        "turn_count": len([m for m in history if m["role"] == "user"]),
    }


@app.delete("/api/chat/{session_id}")
async def clear_session(session_id: str):
    sessions.pop(session_id, None)
    return {"status": "cleared", "session_id": session_id}


@app.get("/api/chat/sessions")
async def list_sessions():
    return {
        "sessions": [
            {
                "id": sid,
                "turns": len([m for m in msgs if m["role"] == "user"]),
                "last_message": msgs[-1]["content"][:80] if msgs else "",
            }
            for sid, msgs in sessions.items()
        ]
    }


@app.post("/api/upload/{project_id}", response_model=UploadResponse)
async def upload_file(project_id: str, file: UploadFile = File(...)):
    allowed = {".md", ".txt", ".pdf", ".docx", ".doc", ".rst", ".json", ".yaml", ".yml"}
    ext = Path(file.filename or "").suffix.lower()

    if ext not in allowed:
        raise HTTPException(400, f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(allowed))}")

    content = await file.read()
    if not content:
        raise HTTPException(400, "File is empty.")
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(413, "File exceeds 10MB limit.")

    # Decode text content for context storage
    text = ""
    try:
        text = content.decode("utf-8", errors="ignore")
    except Exception:
        text = f"[Binary file: {file.filename}]"

    word_count = len(text.split())
    chunks = max(1, word_count // 400)

    # Store project data
    if project_id not in projects:
        projects[project_id] = {"files": [], "chunks": 0, "text_content": ""}
    projects[project_id]["files"].append(file.filename)
    projects[project_id]["chunks"] += chunks
    projects[project_id]["text_content"] += f"\n\n--- {file.filename} ---\n{text[:5000]}"

    return UploadResponse(
        status="indexed",
        project_id=project_id,
        filename=file.filename or "unknown",
        chunks_indexed=chunks,
        word_count=word_count,
    )


@app.post("/api/upload/{project_id}/text")
async def upload_text(project_id: str, name: str, content: str):
    if not content.strip():
        raise HTTPException(400, "Content is empty.")

    word_count = len(content.split())
    chunks = max(1, word_count // 400)

    if project_id not in projects:
        projects[project_id] = {"files": [], "chunks": 0, "text_content": ""}
    projects[project_id]["files"].append(f"{name}.txt")
    projects[project_id]["chunks"] += chunks
    projects[project_id]["text_content"] += f"\n\n--- {name} ---\n{content[:5000]}"

    return {
        "status": "indexed",
        "project_id": project_id,
        "filename": f"{name}.txt",
        "chunks_indexed": chunks,
        "word_count": word_count,
    }


@app.post("/api/upload/{project_id}/bulk")
async def bulk_upload(project_id: str, files: list[UploadFile] = File(...)):
    results = []
    for file in files:
        try:
            resp = await upload_file(project_id, file)
            results.append({"filename": file.filename, "status": "ok", "chunks": resp.chunks_indexed})
        except HTTPException as e:
            results.append({"filename": file.filename, "status": "error", "detail": e.detail})
    return {
        "project_id": project_id,
        "files_processed": sum(1 for r in results if r["status"] == "ok"),
        "files_failed": sum(1 for r in results if r["status"] == "error"),
        "results": results,
    }


@app.get("/api/projects")
async def list_projects():
    return {
        "projects": [
            {
                "id": pid,
                "stats": {
                    "chunks": data["chunks"],
                    "files": data["files"],
                    "file_count": len(data["files"]),
                }
            }
            for pid, data in projects.items()
        ]
    }


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    if project_id not in projects:
        raise HTTPException(404, f"Project '{project_id}' not found.")
    data = projects[project_id]
    return {
        "id": project_id,
        "stats": {
            "chunks": data["chunks"],
            "files": data["files"],
            "file_count": len(data["files"]),
        }
    }


@app.delete("/api/projects/{project_id}")
async def delete_project(project_id: str):
    projects.pop(project_id, None)
    return {"status": "deleted", "project_id": project_id}


@app.post("/api/projects/{project_id}/query")
async def query_project(project_id: str, query: str, top_k: int = 3):
    if project_id not in projects:
        raise HTTPException(404, f"Project '{project_id}' not found.")
    ctx = projects[project_id].get("text_content", "")
    result = generate_analysis(query, ctx)
    return {"project_id": project_id, "query": query, "context_chunks": top_k, "result": result["answer"]}


# ─── Runner ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)
