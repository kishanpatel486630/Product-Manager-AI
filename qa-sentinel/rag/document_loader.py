"""
QA-Sentinel — Document Loader
Handles loading various file formats (.md, .txt, .pdf, .docx) for RAG indexing.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("qa-sentinel-loader")

# Supported file types and their handlers
SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf", ".docx", ".doc", ".rst", ".json", ".yaml", ".yml"}


def load_text_file(file_path: str) -> str:
    """Load plain text / markdown files"""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_pdf_file(file_path: str) -> str:
    """Load PDF files using PyPDF2"""
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(file_path)
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        return "\n\n".join(text_parts)
    except ImportError:
        logger.warning("PyPDF2 not installed. Install it: pip install PyPDF2")
        return ""
    except Exception as e:
        logger.error(f"Error reading PDF {file_path}: {e}")
        return ""


def load_docx_file(file_path: str) -> str:
    """Load Word documents using python-docx"""
    try:
        from docx import Document
        doc = Document(file_path)
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        return "\n\n".join(paragraphs)
    except ImportError:
        logger.warning("python-docx not installed. Install it: pip install python-docx")
        return ""
    except Exception as e:
        logger.error(f"Error reading DOCX {file_path}: {e}")
        return ""


def load_document(file_path: str) -> Optional[Dict]:
    """
    Load a document file and return its content with metadata.
    Supports: .md, .txt, .pdf, .docx, .json, .yaml, .rst
    """
    path = Path(file_path)

    if not path.exists():
        logger.error(f"File not found: {file_path}")
        return None

    ext = path.suffix.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        logger.warning(f"Unsupported file type: {ext}. Supported: {SUPPORTED_EXTENSIONS}")
        return None

    # Load based on extension
    content = ""
    if ext in (".md", ".txt", ".rst", ".json", ".yaml", ".yml"):
        content = load_text_file(file_path)
    elif ext == ".pdf":
        content = load_pdf_file(file_path)
    elif ext in (".docx", ".doc"):
        content = load_docx_file(file_path)

    if not content or len(content.strip()) < 50:
        logger.warning(f"File is empty or too short: {file_path}")
        return None

    return {
        "file_path": str(path),
        "file_name": path.name,
        "extension": ext,
        "content": content,
        "word_count": len(content.split()),
        "char_count": len(content),
    }


def load_directory(dir_path: str, recursive: bool = True) -> List[Dict]:
    """
    Load all supported documents from a directory.
    Returns list of document dicts.
    """
    path = Path(dir_path)
    if not path.exists() or not path.is_dir():
        logger.error(f"Directory not found: {dir_path}")
        return []

    documents = []
    pattern = "**/*" if recursive else "*"

    for file_path in path.glob(pattern):
        if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            doc = load_document(str(file_path))
            if doc:
                documents.append(doc)

    logger.info(f"📂 Loaded {len(documents)} documents from {dir_path}")
    return documents


def load_from_bytes(filename: str, content_bytes: bytes) -> Optional[Dict]:
    """
    Load document from raw bytes (for file upload API).
    """
    ext = Path(filename).suffix.lower()

    if ext in (".md", ".txt", ".rst", ".json", ".yaml", ".yml"):
        content = content_bytes.decode("utf-8", errors="ignore")
    elif ext == ".pdf":
        # Write to temp file for PyPDF2
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
            tmp.write(content_bytes)
            tmp_path = tmp.name
        content = load_pdf_file(tmp_path)
        Path(tmp_path).unlink(missing_ok=True)
    elif ext in (".docx", ".doc"):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
            tmp.write(content_bytes)
            tmp_path = tmp.name
        content = load_docx_file(tmp_path)
        Path(tmp_path).unlink(missing_ok=True)
    else:
        return None

    if not content or len(content.strip()) < 50:
        return None

    return {
        "file_path": filename,
        "file_name": filename,
        "extension": ext,
        "content": content,
        "word_count": len(content.split()),
        "char_count": len(content),
    }
