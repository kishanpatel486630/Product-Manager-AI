"""
QA-Sentinel — API Tests
Tests for all FastAPI endpoints using httpx.
"""

import pytest
import httpx
from pathlib import Path

BASE_URL = "http://localhost:8001"


@pytest.fixture
def client():
    """Create test client"""
    return httpx.Client(base_url=BASE_URL, timeout=60.0)


class TestHealthEndpoints:
    """Test system health endpoints"""

    def test_root(self, client):
        r = client.get("/")
        assert r.status_code == 200
        data = r.json()
        assert data["name"] == "QA-Sentinel"
        assert "version" in data

    def test_health(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        data = r.json()
        assert "status" in data


class TestAnalyzeEndpoint:
    """Test /api/analyze endpoint"""

    def test_analyze_basic(self, client):
        r = client.post("/api/analyze", json={
            "question": "Generate test cases for a login feature with email and password"
        })
        assert r.status_code == 200
        data = r.json()
        assert "answer" in data
        assert "session_id" in data
        assert len(data["answer"]) > 50

    def test_analyze_with_project_id(self, client):
        r = client.post("/api/analyze", json={
            "question": "What test cases do I need?",
            "project_id": "test-project"
        })
        assert r.status_code == 200

    def test_analyze_with_session(self, client):
        # First request
        r1 = client.post("/api/analyze", json={
            "question": "Analyze a user registration form"
        })
        assert r1.status_code == 200
        session_id = r1.json()["session_id"]

        # Follow-up with same session
        r2 = client.post("/api/analyze", json={
            "question": "What about security test cases?",
            "session_id": session_id
        })
        assert r2.status_code == 200

    def test_analyze_empty_question(self, client):
        r = client.post("/api/analyze", json={"question": ""})
        assert r.status_code == 422  # Validation error

    def test_analyze_hindi(self, client):
        r = client.post("/api/analyze", json={
            "question": "Login feature ke test cases batao",
            "language": "hindi"
        })
        assert r.status_code == 200


class TestChatEndpoint:
    """Test /api/chat endpoint"""

    def test_chat_basic(self, client):
        r = client.post("/api/chat", json={
            "message": "What is regression testing?"
        })
        assert r.status_code == 200
        data = r.json()
        assert "reply" in data
        assert "session_id" in data

    def test_chat_session_continuity(self, client):
        r1 = client.post("/api/chat", json={
            "message": "Tell me about API testing"
        })
        session_id = r1.json()["session_id"]

        r2 = client.post("/api/chat", json={
            "message": "Give me an example",
            "session_id": session_id
        })
        assert r2.json()["turn_count"] == 2

    def test_chat_history(self, client):
        r1 = client.post("/api/chat", json={"message": "Hello"})
        session_id = r1.json()["session_id"]

        r2 = client.get(f"/api/chat/{session_id}/history")
        assert r2.status_code == 200
        assert len(r2.json()["messages"]) >= 2

    def test_clear_session(self, client):
        r1 = client.post("/api/chat", json={"message": "Hello"})
        session_id = r1.json()["session_id"]

        r2 = client.delete(f"/api/chat/{session_id}")
        assert r2.status_code == 200

    def test_list_sessions(self, client):
        r = client.get("/api/chat/sessions")
        assert r.status_code == 200
        assert "sessions" in r.json()


class TestUploadEndpoint:
    """Test /api/upload endpoint"""

    def test_upload_text_file(self, client):
        content = b"# Test Spec\nUsers can login with email and password."
        files = {"file": ("spec.md", content, "text/markdown")}
        r = client.post("/api/upload/test-project", files=files)
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "indexed"
        assert data["project_id"] == "test-project"

    def test_upload_unsupported_type(self, client):
        files = {"file": ("test.exe", b"binary content", "application/octet-stream")}
        r = client.post("/api/upload/test-project", files=files)
        assert r.status_code == 400

    def test_upload_empty_file(self, client):
        files = {"file": ("empty.md", b"", "text/markdown")}
        r = client.post("/api/upload/test-project", files=files)
        assert r.status_code == 400

    def test_upload_text_direct(self, client):
        r = client.post(
            "/api/upload/test-project/text",
            params={
                "name": "direct_spec",
                "content": "Users can register with email, password, and name. "
                           "Password must be at least 8 characters with one uppercase letter."
            }
        )
        assert r.status_code == 200


class TestProjectsEndpoint:
    """Test /api/projects endpoint"""

    def test_list_projects(self, client):
        r = client.get("/api/projects")
        assert r.status_code == 200
        assert "projects" in r.json()

    def test_get_project_info(self, client):
        # First upload a file
        content = b"# Project Spec\nUsers can do things. " * 10
        files = {"file": ("spec.md", content, "text/markdown")}
        client.post("/api/upload/info-test", files=files)

        r = client.get("/api/projects/info-test")
        assert r.status_code == 200

    def test_query_project_context(self, client):
        r = client.post(
            "/api/projects/test-project/query",
            params={"query": "login feature", "top_k": 3}
        )
        assert r.status_code == 200

    def test_delete_project(self, client):
        # Upload first
        content = b"# Delete Test\nSome content here for testing delete. " * 5
        files = {"file": ("delete.md", content, "text/markdown")}
        client.post("/api/upload/delete-me", files=files)

        r = client.delete("/api/projects/delete-me")
        assert r.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
