"""
QA-Sentinel — RAG Retriever
High-level retrieval interface that combines document loading + vector search.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional

from .build_vectorstore import QASentinelRAG
from .document_loader import load_document, load_directory, load_from_bytes

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("qa-sentinel-retriever")


class ProjectRetriever:
    """
    High-level retriever that manages project documents and RAG queries.
    Combines document loading, indexing, and retrieval in one interface.
    """

    def __init__(self):
        self.rag = QASentinelRAG()

    def index_file(self, project_id: str, file_path: str) -> Optional[Dict]:
        """Load and index a single file"""
        doc = load_document(file_path)
        if not doc:
            return None

        result = self.rag.index_document(
            project_id=project_id,
            file_path=doc["file_name"],
            content=doc["content"]
        )
        return result

    def index_uploaded_file(
        self,
        project_id: str,
        filename: str,
        content_bytes: bytes
    ) -> Optional[Dict]:
        """Load and index an uploaded file from bytes"""
        doc = load_from_bytes(filename, content_bytes)
        if not doc:
            return None

        result = self.rag.index_document(
            project_id=project_id,
            file_path=filename,
            content=doc["content"]
        )
        result["word_count"] = doc["word_count"]
        return result

    def index_directory(self, project_id: str, dir_path: str) -> List[Dict]:
        """Load and index all supported files from a directory"""
        documents = load_directory(dir_path)
        results = []
        for doc in documents:
            result = self.rag.index_document(
                project_id=project_id,
                file_path=doc["file_name"],
                content=doc["content"]
            )
            results.append(result)
        return results

    def index_text(self, project_id: str, name: str, content: str) -> Dict:
        """Index raw text content directly"""
        return self.rag.index_document(
            project_id=project_id,
            file_path=name,
            content=content
        )

    def query(self, project_id: str, question: str, top_k: int = 5) -> List[Dict]:
        """Search project documents for relevant context"""
        return self.rag.retrieve(project_id, question, top_k=top_k)

    def get_enriched_prompt(self, project_id: str, user_query: str) -> str:
        """Get a prompt enriched with project context"""
        return self.rag.build_context_prompt(project_id, user_query)

    def list_projects(self) -> List[str]:
        """List all indexed projects"""
        return self.rag.list_projects()

    def get_project_info(self, project_id: str) -> Dict:
        """Get project indexing stats"""
        return self.rag.get_project_stats(project_id)

    def delete_project(self, project_id: str) -> bool:
        """Delete all indexed data for a project"""
        return self.rag.delete_project(project_id)
