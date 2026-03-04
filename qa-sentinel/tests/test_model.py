"""
QA-Sentinel — Model Tests
Tests for the core model, RAG, and personality components.
"""

import pytest
import sys
from pathlib import Path

# Add project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class TestPersonality:
    """Test the personality engine"""

    def test_opening_hooks(self):
        from model.personality import QASentinelPersonality

        hook = QASentinelPersonality.get_opening("bug_found")
        assert isinstance(hook, str)
        assert len(hook) > 10

    def test_severity_levels(self):
        from model.personality import QASentinelPersonality

        for level in ["critical", "high", "medium", "low"]:
            sev = QASentinelPersonality.get_severity(level)
            assert "label" in sev
            assert "tone" in sev
            assert "impact" in sev

    def test_closing_offers(self):
        from model.personality import QASentinelPersonality

        closing = QASentinelPersonality.get_closing()
        assert isinstance(closing, str)
        assert "?" in closing  # Should be a question/offer

    def test_tc_categories(self):
        from model.personality import QASentinelPersonality

        for cat in ["ui", "api", "security", "performance", "e2e"]:
            info = QASentinelPersonality.get_tc_category(cat)
            assert "prefix" in info
            assert info["prefix"].startswith("TC-")

    def test_format_tc_id(self):
        from model.personality import QASentinelPersonality

        tc_id = QASentinelPersonality.format_test_case_id("api", 5)
        assert tc_id == "TC-API-005"


class TestResponseFormatter:
    """Test the response formatter"""

    def test_format_response(self):
        from model.response_formatter import ResponseFormatter

        formatter = ResponseFormatter()
        raw = "  ## Test Results\n\n\n\n\nSome content<|eot_id|>"
        formatted = formatter.format_response(raw)
        assert "<|eot_id|>" not in formatted
        assert formatted.startswith("## Test Results")

    def test_extract_test_cases(self):
        from model.response_formatter import ResponseFormatter

        formatter = ResponseFormatter()
        response = """
        **TC-API-001: Test Login Endpoint**
        - Priority: CRITICAL
        - Steps: Send POST /login

        **TC-SEC-002: SQL Injection Test**
        - Priority: HIGH
        """
        test_cases = formatter.extract_test_cases(response)
        assert len(test_cases) == 2
        assert test_cases[0]["id"] == "TC-API-001"
        assert test_cases[1]["id"] == "TC-SEC-002"

    def test_count_test_cases(self):
        from model.response_formatter import ResponseFormatter

        formatter = ResponseFormatter()
        response = "TC-UI-001 test, TC-API-002 test, TC-SEC-003 test"
        assert formatter.count_test_cases(response) == 3

    def test_extract_gaps(self):
        from model.response_formatter import ResponseFormatter

        formatter = ResponseFormatter()
        response = """
        Gap 1: No pagination specified for user list
        Gap 2: Password requirements not defined
        Missing: Rate limiting not mentioned
        """
        gaps = formatter.extract_gaps(response)
        assert len(gaps) >= 2

    def test_response_stats(self):
        from model.response_formatter import ResponseFormatter

        formatter = ResponseFormatter()
        response = """
        ## 🔍 Analysis

        **TC-API-001: Test endpoint**
        - Priority: CRITICAL

        ⚠️ Gap: Missing validation
        """
        stats = formatter.get_response_stats(response)
        assert stats["test_cases"] >= 1
        assert stats["has_sections"] is True
        assert stats["has_emojis"] is True
        assert stats["has_priority"] is True


class TestDocumentLoader:
    """Test the document loader"""

    def test_load_text_file(self, tmp_path):
        from rag.document_loader import load_document

        test_file = tmp_path / "test.md"
        test_file.write_text("# Test Project\n\nUsers can login with email and password. " * 10)

        doc = load_document(str(test_file))
        assert doc is not None
        assert doc["extension"] == ".md"
        assert doc["word_count"] > 10

    def test_load_from_bytes(self):
        from rag.document_loader import load_from_bytes

        content = b"# Test Spec\nUsers can register and login. " * 10
        doc = load_from_bytes("spec.md", content)
        assert doc is not None
        assert doc["word_count"] > 10

    def test_unsupported_extension(self):
        from rag.document_loader import load_document

        doc = load_document("test.exe")
        assert doc is None


class TestRAG:
    """Test the RAG vector store"""

    def test_index_and_retrieve(self, tmp_path):
        from rag.build_vectorstore import QASentinelRAG

        # Create RAG with temp directory
        rag = QASentinelRAG(vector_store_dir=str(tmp_path / "vectors"))

        # Index a document
        content = (
            "The login feature allows users to authenticate with email and password. "
            "After 5 failed attempts, the account is locked for 30 minutes. "
            "Users can reset their password via email link. "
            "Two-factor authentication is optional but recommended." * 3
        )
        result = rag.index_document("test-project", "login_spec.md", content)
        assert result["status"] == "indexed"
        assert result["chunks"] > 0

        # Retrieve relevant content
        chunks = rag.retrieve("test-project", "password reset", top_k=3)
        assert len(chunks) > 0
        # At least one chunk should mention "password"
        assert any("password" in c["text"].lower() for c in chunks)

    def test_project_stats(self, tmp_path):
        from rag.build_vectorstore import QASentinelRAG

        rag = QASentinelRAG(vector_store_dir=str(tmp_path / "vectors"))
        rag.index_document("stats-test", "spec.md", "Some test content " * 50)

        stats = rag.get_project_stats("stats-test")
        assert stats["chunks"] > 0
        assert "spec.md" in stats["files"]

    def test_delete_project(self, tmp_path):
        from rag.build_vectorstore import QASentinelRAG

        rag = QASentinelRAG(vector_store_dir=str(tmp_path / "vectors"))
        rag.index_document("delete-test", "spec.md", "Content " * 50)
        assert rag.delete_project("delete-test") is True


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
