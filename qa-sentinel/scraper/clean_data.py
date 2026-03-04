"""
QA-Sentinel — Data Cleaning Pipeline
Cleans and normalizes scraped data before training.
"""

import json
import logging
import re
from pathlib import Path
from typing import List, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("qa-sentinel-cleaner")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Noise phrases to strip from web-scraped content
NOISE_PHRASES = [
    "accept cookies", "accept all", "cookie policy", "privacy policy",
    "subscribe to newsletter", "subscribe now", "sign up for free",
    "javascript is required", "enable javascript", "loading...",
    "share on twitter", "share on facebook", "share on linkedin",
    "advertisement", "sponsored content", "related articles",
    "leave a comment", "post a comment", "join the discussion",
    "download our app", "get started free", "start your free trial",
    "we use cookies", "this site uses cookies",
    "© copyright", "all rights reserved",
    "click here to", "read more about",
]

# Min quality thresholds
MIN_WORD_COUNT = 100
MIN_UNIQUE_WORDS_RATIO = 0.2  # At least 20% unique words
MAX_WORD_COUNT = 10000


def clean_text(text: str) -> str:
    """Deep clean scraped text content"""
    if not text:
        return ""

    lines = text.split("\n")
    cleaned_lines = []

    for line in lines:
        line = line.strip()

        # Skip empty or very short lines
        if not line or len(line) < 10:
            continue

        # Skip noise lines
        if any(noise in line.lower() for noise in NOISE_PHRASES):
            continue

        # Skip lines that are just URLs
        if line.startswith("http://") or line.startswith("https://"):
            continue

        # Skip lines that are mostly special characters
        alpha_ratio = sum(c.isalpha() for c in line) / max(len(line), 1)
        if alpha_ratio < 0.3:
            continue

        # Remove excessive whitespace within line
        line = re.sub(r'\s+', ' ', line)

        cleaned_lines.append(line)

    # Remove consecutive duplicate lines
    deduped = []
    for line in cleaned_lines:
        if not deduped or line != deduped[-1]:
            deduped.append(line)

    return "\n".join(deduped)


def assess_quality(text: str) -> dict:
    """Assess content quality and return metrics"""
    words = text.split()
    word_count = len(words)
    unique_words = len(set(w.lower() for w in words))
    unique_ratio = unique_words / max(word_count, 1)

    # Check for QA-relevant keywords
    qa_keywords = [
        "test", "testing", "bug", "defect", "quality", "automation",
        "manual", "regression", "performance", "security", "api",
        "test case", "expected result", "actual result", "steps",
        "requirement", "specification", "user story", "acceptance",
        "validation", "verification", "smoke", "sanity", "integration",
        "unit test", "e2e", "end-to-end", "penetration", "vulnerability",
    ]
    qa_relevance = sum(1 for kw in qa_keywords if kw in text.lower())

    return {
        "word_count": word_count,
        "unique_words": unique_words,
        "unique_ratio": round(unique_ratio, 3),
        "qa_relevance_score": qa_relevance,
        "has_code_examples": bool(re.search(r'```|def |function |class |import ', text)),
        "has_structured_content": bool(re.search(r'##|###|\d\.\s|\-\s', text)),
    }


def clean_document(doc: dict) -> Optional[dict]:
    """Clean a single scraped document and assess quality"""
    content = doc.get("content", "")
    cleaned = clean_text(content)

    if not cleaned:
        return None

    quality = assess_quality(cleaned)

    # Filter by quality
    if quality["word_count"] < MIN_WORD_COUNT:
        return None
    if quality["word_count"] > MAX_WORD_COUNT:
        # Truncate very long articles
        words = cleaned.split()[:MAX_WORD_COUNT]
        cleaned = " ".join(words)
        quality["word_count"] = MAX_WORD_COUNT
        quality["truncated"] = True

    if quality["unique_ratio"] < MIN_UNIQUE_WORDS_RATIO:
        return None  # Too repetitive

    # Build cleaned document
    return {
        "url": doc.get("url", ""),
        "title": doc.get("title", ""),
        "category": doc.get("category", "general"),
        "content": cleaned,
        "headings": doc.get("headings", []),
        "quality": quality,
        "scraped_at": doc.get("scraped_at", ""),
        "cleaned_at": __import__("datetime").datetime.now().isoformat()
    }


def clean_all_raw_data() -> List[dict]:
    """Process all raw scraped JSON files"""
    all_cleaned = []
    stats = {"total_raw": 0, "total_cleaned": 0, "removed": 0}

    for json_file in sorted(RAW_DIR.glob("*.json")):
        logger.info(f"\n📄 Processing: {json_file.name}")

        with open(json_file, encoding="utf-8") as f:
            raw_data = json.load(f)

        if not isinstance(raw_data, list):
            raw_data = [raw_data]

        file_cleaned = []
        for doc in raw_data:
            stats["total_raw"] += 1
            cleaned = clean_document(doc)
            if cleaned:
                file_cleaned.append(cleaned)
                stats["total_cleaned"] += 1
            else:
                stats["removed"] += 1

        all_cleaned.extend(file_cleaned)
        logger.info(f"  → {len(file_cleaned)}/{len(raw_data)} documents passed cleaning")

    # Save cleaned data
    output_file = PROCESSED_DIR / "cleaned_data.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_cleaned, f, indent=2, ensure_ascii=False)

    logger.info(f"\n{'=' * 55}")
    logger.info(f"✅ CLEANING COMPLETE")
    logger.info(f"   Raw documents: {stats['total_raw']}")
    logger.info(f"   Cleaned kept:  {stats['total_cleaned']}")
    logger.info(f"   Removed:       {stats['removed']}")
    logger.info(f"   Output: {output_file}")
    logger.info(f"{'=' * 55}")

    return all_cleaned


if __name__ == "__main__":
    clean_all_raw_data()
