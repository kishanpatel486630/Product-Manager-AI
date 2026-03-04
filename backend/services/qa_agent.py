"""
QA Agent service — generates test cases from markdown content.
Uses OpenAI GPT-4 when available, falls back to mock data in demo mode.
"""
import json
import logging
from typing import Optional
from openai import AsyncOpenAI
from config import get_settings
from services.orchestrator import is_mock_mode
from services.mock_qa_data import generate_mock_test_cases, generate_mock_summary

logger = logging.getLogger(__name__)
settings = get_settings()

client = AsyncOpenAI(api_key=settings.openai_api_key)

# ── Prompts ──────────────────────────────────────────────

TEST_CASE_GENERATOR_PROMPT = """You are a senior QA engineer. Analyze the provided requirements document and generate comprehensive test cases.

For each test case, output JSON with this exact structure:
{
  "test_cases": [
    {
      "category": "ui|api|e2e|workflow|performance|security|integration|regression",
      "title": "Clear, descriptive title",
      "description": "What this test verifies",
      "preconditions": "Required state before testing",
      "test_steps": [
        {"step_number": 1, "action": "What to do", "expected": "What should happen"}
      ],
      "expected_result": "Overall expected outcome",
      "severity": "critical|high|medium|low",
      "priority": "p0|p1|p2|p3"
    }
  ]
}

Guidelines:
- Generate at least 20-30 test cases across multiple categories
- Cover positive, negative, edge, and boundary scenarios
- Include UI, API, E2E, workflow, and performance test cases
- Assign proper severity and priority based on business impact
- Test steps should be specific and actionable
- ONLY output valid JSON, no extra text"""

AI_SUMMARY_PROMPT = """You are a QA lead analyzing test execution results. Generate a comprehensive summary.

Provide:
1. Overall quality assessment
2. Risk analysis per category
3. Key findings and patterns
4. Recommendations for improvement
5. Go/No-Go recommendation

Be specific, reference test case numbers, and provide actionable insights.
Format as clean Markdown."""

SINGLE_CASE_SUGGESTER_PROMPT = """You are a QA engineer. Based on the context provided, suggest a single additional test case that would improve coverage.

Output JSON:
{
  "category": "...",
  "title": "...",
  "description": "...",
  "preconditions": "...",
  "test_steps": [{"step_number": 1, "action": "...", "expected": "..."}],
  "expected_result": "...",
  "severity": "...",
  "priority": "..."
}

ONLY output valid JSON."""


# ── Agent Functions ──────────────────────────────────────

async def generate_test_cases_from_content(content: str) -> list[dict]:
    """Generate test cases from markdown content using AI or mock."""
    if is_mock_mode():
        logger.info("QA Agent: Using mock mode — generating mock test cases")
        return generate_mock_test_cases()

    try:
        logger.info("QA Agent: Generating test cases with GPT-4")
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": TEST_CASE_GENERATOR_PROMPT},
                {"role": "user", "content": f"Generate test cases from this requirements document:\n\n{content}"},
            ],
            temperature=0.3,
            max_tokens=8192,
            response_format={"type": "json_object"},
        )
        result = json.loads(response.choices[0].message.content)
        cases = result.get("test_cases", [])
        logger.info(f"QA Agent: Generated {len(cases)} test cases")
        return cases
    except Exception as e:
        logger.error(f"QA Agent failed, falling back to mock: {e}")
        return generate_mock_test_cases()


async def generate_ai_summary(
    project_name: str,
    test_results: list[dict],
    total: int,
    passed: int,
    failed: int,
    blocked: int,
) -> str:
    """Generate an AI analysis summary of test results."""
    if is_mock_mode():
        logger.info("QA Agent: Using mock summary")
        return generate_mock_summary(project_name, total, passed, failed)

    try:
        results_text = "\n".join([
            f"- {tc['tc_number']} [{tc['category']}] {tc['title']}: {tc['status']} (Severity: {tc['severity']})"
            for tc in test_results
        ])

        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": AI_SUMMARY_PROMPT},
                {"role": "user", "content": f"""Project: {project_name}
Total: {total} | Passed: {passed} | Failed: {failed} | Blocked: {blocked}

Test Results:
{results_text}

Generate a detailed QA summary report."""},
            ],
            temperature=0.4,
            max_tokens=4096,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"AI summary failed, using mock: {e}")
        return generate_mock_summary(project_name, total, passed, failed)


async def suggest_additional_test_case(
    existing_cases: list[dict],
    project_context: str,
) -> Optional[dict]:
    """Suggest one additional test case based on existing coverage."""
    if is_mock_mode():
        return {
            "category": "security",
            "title": "SQL Injection prevention on search endpoint",
            "description": "Verify search input is sanitized against SQL injection",
            "preconditions": "Search endpoint is accessible",
            "test_steps": [
                {"step_number": 1, "action": "Enter SQL injection payload in search", "expected": "Input is sanitized"},
                {"step_number": 2, "action": "Check server logs", "expected": "No SQL errors logged"},
            ],
            "expected_result": "Application safely handles malicious SQL input",
            "severity": "critical",
            "priority": "p0",
        }

    try:
        existing_text = "\n".join([f"- [{c['category']}] {c['title']}" for c in existing_cases[:30]])
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SINGLE_CASE_SUGGESTER_PROMPT},
                {"role": "user", "content": f"Context: {project_context}\n\nExisting test cases:\n{existing_text}\n\nSuggest one additional test case to improve coverage."},
            ],
            temperature=0.5,
            max_tokens=1024,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        logger.error(f"Suggest test case failed: {e}")
        return None
