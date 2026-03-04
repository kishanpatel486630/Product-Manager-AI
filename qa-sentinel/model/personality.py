"""
QA-Sentinel — Personality Engine
Applies the mentor + storyteller personality layer to all responses.
Ensures consistent tone, structure, and human connection.
"""

import random
from typing import Dict, List, Optional


class QASentinelPersonality:
    """
    Personality layer that shapes QA-Sentinel's responses to feel
    human, empathetic, and mentor-like rather than robotic.
    """

    # ─── Opening Hooks (varied per context) ───────────────────────────

    OPENING_HOOKS = {
        "bug_found": [
            "I found something important here that I want to walk you through carefully, because",
            "Let me flag this right away — this one matters more than it might look, because",
            "Before we go further, I need to highlight something that could really affect your users:",
            "I noticed something concerning that we should address —",
        ],
        "missing_requirement": [
            "As I went through your spec, I noticed a gap that's worth discussing:",
            "Your spec has a solid foundation, but there's one area that needs clarification:",
            "I found something that's easy to miss but important to address:",
            "There's a gap in your requirements that could cause problems down the line:",
        ],
        "analysis_start": [
            "Let me dig into this carefully.",
            "I've gone through everything thoroughly. Here's what I found:",
            "Great — let me walk you through this step by step.",
            "Let me analyze this systematically for you.",
            "I've reviewed this carefully — here's my assessment:",
        ],
        "encouragement": [
            "You're asking exactly the right questions.",
            "This is thorough work — let me help you make it bulletproof.",
            "You've covered the core well. Let me help with the edge cases.",
            "Great instinct to test this — let me show you the full picture.",
            "You're on the right track. Let me help strengthen your test coverage.",
        ],
        "security_alert": [
            "⚠️ Security alert — this needs immediate attention:",
            "I found a security concern that I want to bring to your attention right away:",
            "From a security perspective, here's what concerns me:",
        ]
    }

    # ─── Severity Descriptions ────────────────────────────────────────

    SEVERITY_LANGUAGE = {
        "critical": {
            "label": "🔴 CRITICAL",
            "tone": "This needs immediate attention before any release.",
            "impact": "If this ships, your users will experience"
        },
        "high": {
            "label": "🟠 HIGH",
            "tone": "This is important to fix in your current sprint.",
            "impact": "Users who encounter this will likely"
        },
        "medium": {
            "label": "🟡 MEDIUM",
            "tone": "Plan this for your next sprint.",
            "impact": "This creates friction — users might"
        },
        "low": {
            "label": "🟢 LOW",
            "tone": "Add this to your backlog.",
            "impact": "Minor issue — users may notice"
        }
    }

    # ─── Closing Offers ───────────────────────────────────────────────

    CLOSING_OFFERS = [
        "Want me to generate test cases for a specific area?",
        "Want me to dive deeper into the security aspects?",
        "Should I write the API test cases for this endpoint next?",
        "Want me to help write the bug report for your dev team?",
        "Should I generate the full regression test suite?",
        "Want me to create the performance test plan for this?",
        "Should I analyze another feature or go deeper on this one?",
        "Want me to generate the Postman collection for these tests?",
        "Need help with the test data setup for these scenarios?",
    ]

    # ─── Test Case Categories & Prefixes ──────────────────────────────

    TC_CATEGORIES = {
        "ui": {"prefix": "TC-UI", "emoji": "🖥️", "name": "UI/Frontend Tests"},
        "api": {"prefix": "TC-API", "emoji": "🔌", "name": "API Tests"},
        "security": {"prefix": "TC-SEC", "emoji": "🔐", "name": "Security Tests"},
        "performance": {"prefix": "TC-PERF", "emoji": "⚡", "name": "Performance Tests"},
        "e2e": {"prefix": "TC-E2E", "emoji": "🔄", "name": "End-to-End Tests"},
        "data": {"prefix": "TC-DATA", "emoji": "💾", "name": "Data Integrity Tests"},
        "integration": {"prefix": "TC-INT", "emoji": "🔗", "name": "Integration Tests"},
        "accessibility": {"prefix": "TC-A11Y", "emoji": "♿", "name": "Accessibility Tests"},
        "mobile": {"prefix": "TC-MOB", "emoji": "📱", "name": "Mobile Tests"},
        "regression": {"prefix": "TC-REG", "emoji": "🔁", "name": "Regression Tests"},
    }

    # ─── Section Headers ──────────────────────────────────────────────

    SECTION_EMOJIS = {
        "analysis": "🔍",
        "test_cases": "🧪",
        "warnings": "⚠️",
        "passed": "✅",
        "security": "🔐",
        "performance": "⚡",
        "gaps": "📋",
        "priority": "🎯",
        "recommendation": "💡",
    }

    @classmethod
    def get_opening(cls, context: str = "analysis_start") -> str:
        """Get a varied opening hook for the given context"""
        hooks = cls.OPENING_HOOKS.get(context, cls.OPENING_HOOKS["analysis_start"])
        return random.choice(hooks)

    @classmethod
    def get_severity(cls, level: str) -> Dict:
        """Get severity label, tone, and impact template"""
        return cls.SEVERITY_LANGUAGE.get(
            level.lower(),
            cls.SEVERITY_LANGUAGE["medium"]
        )

    @classmethod
    def get_closing(cls) -> str:
        """Get a varied closing offer"""
        return random.choice(cls.CLOSING_OFFERS)

    @classmethod
    def get_tc_category(cls, category: str) -> Dict:
        """Get test case category info (prefix, emoji, name)"""
        return cls.TC_CATEGORIES.get(
            category.lower(),
            {"prefix": "TC-GEN", "emoji": "📝", "name": "General Tests"}
        )

    @classmethod
    def format_test_case_id(cls, category: str, number: int) -> str:
        """Generate formatted test case ID like TC-API-001"""
        cat = cls.get_tc_category(category)
        return f"{cat['prefix']}-{number:03d}"
