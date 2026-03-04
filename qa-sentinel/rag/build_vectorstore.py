"""
QA-Sentinel — RAG Vector Store
ChromaDB-based vector store for project file memory.
Gives QA-Sentinel context about YOUR specific project.
"""

import hashlib
import logging
from pathlib import Path
from typing import Dict, List, Optional

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("qa-sentinel-rag")

BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_STORE_DIR = str(BASE_DIR / "data" / "vector_store")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Fast, good quality, runs 100% locally


class QASentinelRAG:
    """
    RAG system that gives QA-Sentinel memory of your project files.
    Upload .md, .pdf, .txt, .docx files and the model will reference them
    when answering questions about your specific project.
    """

    def __init__(self, vector_store_dir: str = None, embedding_model: str = None):
        store_dir = vector_store_dir or VECTOR_STORE_DIR

        # Initialize ChromaDB (fully local, no cloud dependency)
        self.client = chromadb.PersistentClient(
            path=store_dir,
            settings=Settings(anonymized_telemetry=False)
        )

        # Load embedding model locally (~90MB first download)
        model_name = embedding_model or EMBEDDING_MODEL
        logger.info(f"Loading embedding model: {model_name}...")
        self.embedder = SentenceTransformer(model_name)
        logger.info("✅ Embedding model ready")

    def get_or_create_collection(self, project_id: str):
        """Each project gets its own isolated vector collection"""
        safe_name = project_id.replace(" ", "_").replace("-", "_")[:60]
        return self.client.get_or_create_collection(
            name=f"project_{safe_name}",
            metadata={"hnsw:space": "cosine"}
        )

    def index_document(
        self,
        project_id: str,
        file_path: str,
        content: str,
        chunk_size: int = 400,
        overlap: int = 50
    ) -> Dict:
        """
        Index a document into the vector store.
        Splits into overlapping chunks for better retrieval accuracy.
        """
        collection = self.get_or_create_collection(project_id)

        # Split content into overlapping chunks
        chunks = self._chunk_text(content, chunk_size=chunk_size, overlap=overlap)
        if not chunks:
            return {"status": "empty", "chunks": 0}

        # Generate embeddings
        embeddings = self.embedder.encode(chunks, show_progress_bar=False)

        # Create unique IDs for each chunk
        ids = [
            hashlib.md5(f"{file_path}_{i}_{chunk[:50]}".encode()).hexdigest()
            for i, chunk in enumerate(chunks)
        ]

        # Store in ChromaDB with metadata
        collection.upsert(
            documents=chunks,
            embeddings=embeddings.tolist(),
            ids=ids,
            metadatas=[{
                "source_file": file_path,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "project_id": project_id,
                "word_count": len(chunk.split())
            } for i, chunk in enumerate(chunks)]
        )

        logger.info(f"✅ Indexed {len(chunks)} chunks from {file_path} "
                     f"(project: {project_id})")

        return {
            "status": "indexed",
            "file": file_path,
            "chunks": len(chunks),
            "total_words": sum(len(c.split()) for c in chunks)
        }

    def retrieve(
        self,
        project_id: str,
        query: str,
        top_k: int = 5,
        relevance_threshold: float = 0.5
    ) -> List[Dict]:
        """
        Retrieve most relevant context chunks for a query.
        Returns list of dicts with text + metadata + score.
        """
        collection = self.get_or_create_collection(project_id)

        # Check collection has documents
        if collection.count() == 0:
            return []

        # Embed the query
        query_embedding = self.embedder.encode([query])

        # Search
        results = collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=min(top_k, collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        # Filter by relevance score and build results
        relevant = []
        for doc, meta, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            if distance < relevance_threshold:
                relevant.append({
                    "text": doc,
                    "source": meta.get("source_file", "unknown"),
                    "chunk_index": meta.get("chunk_index", 0),
                    "score": round(1 - distance, 3),  # Convert distance to similarity
                })

        return relevant

    def build_context_prompt(self, project_id: str, user_query: str) -> str:
        """Build enriched prompt with retrieved project context"""
        relevant_chunks = self.retrieve(project_id, user_query)

        if not relevant_chunks:
            return user_query

        # Format context with source attribution
        context_parts = []
        for i, chunk in enumerate(relevant_chunks, 1):
            source = chunk["source"]
            score = chunk["score"]
            context_parts.append(
                f"[Context {i} — from {source} (relevance: {score})]:\n{chunk['text']}"
            )

        context = "\n\n---\n\n".join(context_parts)

        return f"""Here is relevant context from the project files:

{context}

---

Based on the above project context, answer this question:
{user_query}"""

    def list_projects(self) -> List[str]:
        """List all indexed projects"""
        collections = self.client.list_collections()
        return [
            c.name.replace("project_", "", 1)
            for c in collections
            if c.name.startswith("project_")
        ]

    def get_project_stats(self, project_id: str) -> Dict:
        """Get stats about an indexed project"""
        collection = self.get_or_create_collection(project_id)
        count = collection.count()

        if count == 0:
            return {"project_id": project_id, "chunks": 0, "files": []}

        # Get unique source files
        all_data = collection.get(include=["metadatas"])
        files = set()
        for meta in all_data["metadatas"]:
            files.add(meta.get("source_file", "unknown"))

        return {
            "project_id": project_id,
            "chunks": count,
            "files": list(files),
            "file_count": len(files)
        }

    def delete_project(self, project_id: str) -> bool:
        """Delete all vectors for a project"""
        try:
            safe_name = project_id.replace(" ", "_").replace("-", "_")[:60]
            self.client.delete_collection(f"project_{safe_name}")
            logger.info(f"🗑️ Deleted project: {project_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete project {project_id}: {e}")
            return False

    def _chunk_text(
        self,
        text: str,
        chunk_size: int = 400,
        overlap: int = 50
    ) -> List[str]:
        """Split text into overlapping word-based chunks"""
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if len(chunk.strip()) > 50:  # Skip tiny chunks
                chunks.append(chunk)
        return chunks
