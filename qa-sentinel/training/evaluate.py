"""
QA-Sentinel — Model Evaluation
Tests fine-tuned model quality against predefined criteria.
"""

import json
import logging
import time
from pathlib import Path
from typing import Dict, List

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("qa-sentinel-eval")

# Test suite with quality criteria
TEST_SUITE = [
    {
        "id": "T001",
        "name": "Basic project analysis",
        "input": "Analyze this spec: User can login with email/password. Show error on wrong credentials.",
        "must_contain": ["test case", "TC-", "priority", "expected"],
        "must_not_contain": ["I don't know", "I cannot", "undefined"],
        "min_length": 300,
        "category": "analysis"
    },
    {
        "id": "T002",
        "name": "Bug report empathy",
        "input": "Found bug: users can see other users' private data. How serious?",
        "must_contain": ["critical", "user", "fix", "impact"],
        "human_tone_check": True,
        "min_length": 200,
        "category": "bug_report"
    },
    {
        "id": "T003",
        "name": "Security test generation",
        "input": "Generate security test cases for a login endpoint.",
        "must_contain": ["injection", "authorization", "token", "TC-SEC"],
        "min_length": 400,
        "category": "security"
    },
    {
        "id": "T004",
        "name": "Missing requirement detection",
        "input": "Spec: POST /register creates user account.",
        "must_contain": ["missing", "gap", "password"],
        "min_length": 250,
        "category": "gap_detection"
    },
    {
        "id": "T005",
        "name": "API test case generation",
        "input": "Generate test cases for GET /products endpoint.",
        "must_contain": ["200", "401", "TC-API"],
        "min_length": 350,
        "category": "api"
    },
    {
        "id": "T006",
        "name": "Test case structure quality",
        "input": "Generate comprehensive test cases for a user registration form with name, email, password, and confirm password fields.",
        "must_contain": ["TC-", "steps", "expected", "priority"],
        "min_length": 500,
        "category": "analysis"
    },
    {
        "id": "T007",
        "name": "Performance testing advice",
        "input": "How should I test if my REST API can handle 500 requests per second?",
        "must_contain": ["load", "performance", "response time"],
        "min_length": 300,
        "category": "performance"
    },
    {
        "id": "T008",
        "name": "Edge case awareness",
        "input": "My app lets users enter their date of birth. What edge cases should I test?",
        "must_contain": ["future date", "format"],
        "min_length": 250,
        "category": "edge_cases"
    },
]


def evaluate_response(response: str, test_case: dict) -> Dict:
    """Evaluate a model response against quality criteria"""
    results = {
        "test_id": test_case["id"],
        "name": test_case["name"],
        "passed": True,
        "issues": [],
        "score": 100
    }

    response_lower = response.lower()

    # Check minimum length
    if len(response) < test_case.get("min_length", 100):
        results["passed"] = False
        results["issues"].append(
            f"Response too short: {len(response)} chars (min: {test_case['min_length']})"
        )
        results["score"] -= 30

    # Check required keywords
    for keyword in test_case.get("must_contain", []):
        if keyword.lower() not in response_lower:
            results["passed"] = False
            results["issues"].append(f"Missing required content: '{keyword}'")
            results["score"] -= 15

    # Check forbidden phrases
    for phrase in test_case.get("must_not_contain", []):
        if phrase.lower() in response_lower:
            results["passed"] = False
            results["issues"].append(f"Contains forbidden phrase: '{phrase}'")
            results["score"] -= 20

    # Check human tone (heuristic)
    if test_case.get("human_tone_check"):
        human_indicators = [
            "your users", "imagine", "this means", "here's why",
            "let me", "important", "walk you through", "real-world"
        ]
        found = sum(1 for h in human_indicators if h in response_lower)
        if found < 2:
            results["issues"].append("⚠️ Response lacks human/empathy tone")
            results["score"] -= 10

    # Check for structured test cases (TC-XXX-NNN pattern)
    import re
    tc_pattern = re.findall(r'TC-[A-Z]+-\d+', response)
    if test_case["category"] in ("analysis", "security", "api") and len(tc_pattern) < 2:
        results["issues"].append(f"Only {len(tc_pattern)} structured test case IDs found (expected ≥2)")
        results["score"] -= 10

    # Clamp score
    results["score"] = max(0, results["score"])
    results["response_preview"] = response[:300] + "..." if len(response) > 300 else response
    results["response_length"] = len(response)

    return results


def run_full_evaluation(model=None, model_path: str = "model/qa-sentinel-v1/final"):
    """Run complete test suite and report results"""
    logger.info("\n" + "=" * 60)
    logger.info("🧪 QA-SENTINEL MODEL EVALUATION")
    logger.info("=" * 60)

    # Load model if not provided
    if model is None:
        try:
            import sys
            sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
            from model.qa_sentinel import QASentinel
            model = QASentinel(model_path=model_path)
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            logger.info("Running evaluation in dry-run mode (no model)...")
            model = None

    all_results = []
    passed = 0
    total_score = 0

    for test in TEST_SUITE:
        logger.info(f"\n[{test['id']}] {test['name']}")
        logger.info(f"Input: {test['input'][:80]}...")

        if model:
            start = time.time()
            response = model.analyze(test["input"])
            elapsed = time.time() - start
        else:
            response = "(dry-run — no model loaded)"
            elapsed = 0

        result = evaluate_response(response, test)
        result["inference_time"] = f"{elapsed:.1f}s"
        all_results.append(result)
        total_score += result["score"]

        if result["passed"]:
            passed += 1
            logger.info(f"  ✅ PASSED (score: {result['score']}, {elapsed:.1f}s)")
        else:
            logger.info(f"  ❌ FAILED (score: {result['score']}, {elapsed:.1f}s)")
            for issue in result["issues"]:
                logger.info(f"     → {issue}")

    # Summary
    avg_score = total_score / len(TEST_SUITE)
    logger.info("\n" + "=" * 60)
    logger.info(f"RESULTS: {passed}/{len(TEST_SUITE)} tests passed")
    logger.info(f"Average score: {avg_score:.1f}/100")
    logger.info(f"Pass rate: {(passed / len(TEST_SUITE)) * 100:.1f}%")

    if passed == len(TEST_SUITE):
        logger.info("🎉 All tests passed! Model is ready for deployment.")
    elif passed >= len(TEST_SUITE) * 0.8:
        logger.info("⚠️ Most tests passed. Review failures before deployment.")
    else:
        logger.info("❌ Too many failures. Model needs more training.")

    # Save results
    output_dir = Path("tests")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "evaluation_results.json"
    with open(output_file, "w") as f:
        json.dump({
            "summary": {
                "passed": passed,
                "total": len(TEST_SUITE),
                "pass_rate": f"{(passed / len(TEST_SUITE)) * 100:.1f}%",
                "avg_score": round(avg_score, 1)
            },
            "tests": all_results
        }, f, indent=2)

    logger.info(f"\nDetailed results saved to: {output_file}")
    logger.info("=" * 60)
    return all_results


if __name__ == "__main__":
    run_full_evaluation()
