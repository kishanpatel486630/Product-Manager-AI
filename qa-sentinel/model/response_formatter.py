"""
QA-Sentinel — Response Formatter
Formats and structures model responses for consistent quality.
"""

import re
from typing import Dict, List, Optional
from .personality import QASentinelPersonality


class ResponseFormatter:
    """
    Post-processes model outputs to ensure consistent formatting,
    structure, and quality.
    """

    def __init__(self):
        self.personality = QASentinelPersonality()

    def format_response(self, raw_response: str) -> str:
        """Apply formatting rules to raw model output"""
        response = raw_response.strip()

        # Clean up any model artifacts
        response = self._clean_artifacts(response)

        # Ensure proper markdown formatting
        response = self._fix_markdown(response)

        return response

    def _clean_artifacts(self, text: str) -> str:
        """Remove common model output artifacts"""
        # Remove repeated newlines (more than 3)
        text = re.sub(r'\n{4,}', '\n\n\n', text)

        # Remove trailing special tokens
        for token in ["<|eot_id|>", "<|end_of_text|>", "</s>", "<|im_end|>"]:
            text = text.replace(token, "")

        # Remove leading "Assistant:" or "Answer:" prefixes
        text = re.sub(r'^(Assistant|Answer|Response):\s*', '', text, flags=re.IGNORECASE)

        return text.strip()

    def _fix_markdown(self, text: str) -> str:
        """Ensure proper markdown formatting"""
        lines = text.split('\n')
        fixed = []

        for line in lines:
            # Ensure headers have space after #
            line = re.sub(r'^(#{1,6})([^ #])', r'\1 \2', line)

            # Fix bullet points without space
            line = re.sub(r'^(\s*)-([^ ])', r'\1- \2', line)

            fixed.append(line)

        return '\n'.join(fixed)

    def extract_test_cases(self, response: str) -> List[Dict]:
        """Extract structured test cases from a model response"""
        test_cases = []
        # Pattern: TC-XXX-NNN
        tc_pattern = re.compile(
            r'(?:\*\*)?(?P<id>TC-[A-Z]+-\d+):?\s*(?P<title>[^\n*]+)(?:\*\*)?',
            re.MULTILINE
        )

        for match in tc_pattern.finditer(response):
            tc_id = match.group("id")
            title = match.group("title").strip().rstrip("*")

            # Try to extract priority
            priority_match = re.search(
                r'Priority:\s*(CRITICAL|HIGH|MEDIUM|LOW)',
                response[match.end():match.end() + 500],
                re.IGNORECASE
            )
            priority = priority_match.group(1) if priority_match else "MEDIUM"

            # Try to extract category from ID
            cat_match = re.match(r'TC-([A-Z]+)-', tc_id)
            category = cat_match.group(1) if cat_match else "GEN"

            test_cases.append({
                "id": tc_id,
                "title": title,
                "priority": priority.upper(),
                "category": category
            })

        return test_cases

    def count_test_cases(self, response: str) -> int:
        """Count how many test cases are in a response"""
        return len(re.findall(r'TC-[A-Z]+-\d+', response))

    def extract_gaps(self, response: str) -> List[str]:
        """Extract identified spec gaps from response"""
        gaps = []
        # Look for "Gap X:" or "Missing:" patterns
        gap_pattern = re.compile(
            r'(?:Gap\s*\d+|Missing|⚠️\s*GAP)[:\s]+(.+?)(?:\n|$)',
            re.IGNORECASE | re.MULTILINE
        )
        for match in gap_pattern.finditer(response):
            gap_text = match.group(1).strip().rstrip("*")
            if len(gap_text) > 10:
                gaps.append(gap_text)

        return gaps

    def get_response_stats(self, response: str) -> Dict:
        """Get statistics about a model response"""
        return {
            "length": len(response),
            "word_count": len(response.split()),
            "test_cases": self.count_test_cases(response),
            "gaps_found": len(self.extract_gaps(response)),
            "has_sections": bool(re.search(r'^##\s', response, re.MULTILINE)),
            "has_emojis": bool(re.search(r'[🔍🧪⚠️✅🔐⚡🎯📊💡]', response)),
            "has_priority": bool(re.search(r'CRITICAL|HIGH|MEDIUM|LOW', response, re.IGNORECASE)),
        }
