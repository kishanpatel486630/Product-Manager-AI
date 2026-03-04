"""
QA-Sentinel — Web Scraper Pipeline
Scrapes QA knowledge from websites + GitHub issues for training data.
Uses BeautifulSoup (fast) with Playwright fallback (for JS-heavy sites).
"""

import asyncio
import hashlib
import json
import logging
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("qa-sentinel-scraper")

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Load sources from JSON config
SOURCES_FILE = Path(__file__).resolve().parent / "sources.json"


def load_sources() -> dict:
    """Load scraping source URLs from sources.json"""
    with open(SOURCES_FILE) as f:
        return json.load(f)


# ─── Static Page Scraper (fast, requests-based) ──────────────────────

def scrape_page_requests(url: str) -> Optional[dict]:
    """Fast scraping for static pages using requests + BeautifulSoup"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    try:
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove noise elements
        for tag in soup(["script", "style", "nav", "footer", "header",
                         "aside", "advertisement", "iframe", "noscript"]):
            tag.decompose()

        # Extract main content area
        main = (
            soup.find("main") or
            soup.find("article") or
            soup.find(class_=["content", "post-content", "article-body",
                              "entry-content", "post-body", "documentation"]) or
            soup.find("body")
        )

        text = main.get_text(separator="\n", strip=True) if main else ""
        title_tag = soup.find("h1")
        title_text = title_tag.get_text(strip=True) if title_tag else url

        # Extract headings for document structure
        headings = [h.get_text(strip=True) for h in soup.find_all(["h1", "h2", "h3"])]

        # Extract code blocks separately (valuable for test examples)
        code_blocks = [code.get_text(strip=True) for code in soup.find_all(["code", "pre"])]

        return {
            "url": url,
            "title": title_text,
            "content": text,
            "headings": headings,
            "code_blocks": code_blocks[:10],  # Keep top 10 code blocks
            "scraped_at": datetime.now().isoformat(),
            "content_hash": hashlib.md5(text.encode()).hexdigest(),
            "word_count": len(text.split())
        }
    except Exception as e:
        logger.error(f"[requests] Failed {url}: {e}")
        return None


# ─── Dynamic Page Scraper (Playwright for JS-rendered pages) ─────────

async def scrape_page_playwright(url: str) -> Optional[dict]:
    """Playwright-based scraper for JavaScript-heavy pages"""
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        logger.warning("Playwright not installed. Run: playwright install chromium")
        return None

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await context.new_page()

        try:
            await page.goto(url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(2000)
            content = await page.content()

            soup = BeautifulSoup(content, "html.parser")

            for tag in soup(["script", "style", "nav", "footer",
                             "header", "aside", "advertisement"]):
                tag.decompose()

            main = (
                soup.find("main") or
                soup.find("article") or
                soup.find(class_=["content", "post-content", "article-body"]) or
                soup.find("body")
            )

            text = main.get_text(separator="\n", strip=True) if main else ""
            title = soup.find("h1")
            title_text = title.get_text(strip=True) if title else url
            headings = [h.get_text(strip=True) for h in soup.find_all(["h1", "h2", "h3"])]

            return {
                "url": url,
                "title": title_text,
                "content": text,
                "headings": headings,
                "code_blocks": [],
                "scraped_at": datetime.now().isoformat(),
                "content_hash": hashlib.md5(text.encode()).hexdigest(),
                "word_count": len(text.split())
            }
        except Exception as e:
            logger.error(f"[playwright] Failed to scrape {url}: {e}")
            return None
        finally:
            await browser.close()


# ─── GitHub Issues Scraper ────────────────────────────────────────────

def scrape_github_issues(repos: list, max_issues: int = 2000) -> list:
    """Scrape real bug reports from GitHub public repos"""
    token = os.getenv("GITHUB_TOKEN", "")
    headers = {}
    if token:
        headers["Authorization"] = f"token {token}"
        headers["Accept"] = "application/vnd.github+json"

    all_issues = []

    for repo in repos:
        logger.info(f"📦 Scraping GitHub issues: {repo}")
        page_num = 1
        repo_issues = 0

        while len(all_issues) < max_issues:
            url = f"https://api.github.com/repos/{repo}/issues"
            params = {
                "state": "closed",
                "labels": "bug",
                "per_page": 100,
                "page": page_num,
                "sort": "comments",
                "direction": "desc"
            }
            try:
                r = requests.get(url, headers=headers, params=params, timeout=15)

                # Check rate limit
                remaining = int(r.headers.get("X-RateLimit-Remaining", 0))
                if remaining < 5:
                    reset_time = int(r.headers.get("X-RateLimit-Reset", 0))
                    wait = max(reset_time - int(time.time()), 0) + 5
                    logger.warning(f"⏳ GitHub rate limit near. Waiting {wait}s...")
                    time.sleep(wait)

                issues = r.json()
                if not issues or isinstance(issues, dict):
                    break

                for issue in issues:
                    if issue.get("pull_request"):
                        continue  # Skip PRs
                    body = issue.get("body", "")
                    if body and len(body) > 50:
                        all_issues.append({
                            "url": issue["html_url"],
                            "title": issue["title"],
                            "content": body,
                            "labels": [l["name"] for l in issue.get("labels", [])],
                            "category": "bug_reports",
                            "source": "github",
                            "repo": repo,
                            "state": issue.get("state", ""),
                            "comments_count": issue.get("comments", 0),
                            "word_count": len(body.split()),
                            "scraped_at": datetime.now().isoformat()
                        })
                        repo_issues += 1

                page_num += 1
                time.sleep(1)  # Respectful rate limiting

            except Exception as e:
                logger.error(f"GitHub API error for {repo}: {e}")
                break

        logger.info(f"  ✅ Collected {repo_issues} bug reports from {repo}")

    # Save
    output_file = RAW_DIR / "github_bug_reports.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_issues, f, indent=2, ensure_ascii=False)

    logger.info(f"💾 Total GitHub issues saved: {len(all_issues)} → {output_file}")
    return all_issues


# ─── Main Scraping Coordinator ────────────────────────────────────────

async def scrape_all_sources():
    """Main scraping coordinator — scrapes all website sources"""
    sources = load_sources()
    delay = int(os.getenv("SCRAPE_DELAY_SECONDS", 2))

    all_data = []
    seen_hashes = set()

    # Exclude github_repos (handled separately)
    web_sources = {k: v for k, v in sources.items() if k != "github_repos_for_bugs"}
    total_urls = sum(len(urls) for urls in web_sources.values())
    scraped = 0

    for category, urls in web_sources.items():
        logger.info(f"\n{'=' * 55}")
        logger.info(f"📂 CATEGORY: {category.upper()} ({len(urls)} URLs)")
        logger.info(f"{'=' * 55}")

        category_data = []
        for url in urls:
            scraped += 1
            logger.info(f"[{scraped}/{total_urls}] Scraping: {url}")

            # Try fast method first, fall back to Playwright
            result = scrape_page_requests(url)
            if not result or result["word_count"] < 200:
                logger.info("  → Falling back to Playwright...")
                result = await scrape_page_playwright(url)

            if result and result["word_count"] >= 100:
                if result["content_hash"] not in seen_hashes:
                    result["category"] = category
                    seen_hashes.add(result["content_hash"])
                    category_data.append(result)
                    logger.info(f"  ✅ Success: {result['word_count']} words, "
                                f"{len(result.get('headings', []))} headings")
                else:
                    logger.info(f"  ⚠️ Duplicate content — skipped")
            else:
                logger.info(f"  ❌ Failed or content too short")

            time.sleep(delay)  # Respectful rate limiting

        # Save category data
        output_file = RAW_DIR / f"{category}.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(category_data, f, indent=2, ensure_ascii=False)
        logger.info(f"\n💾 Saved {len(category_data)} pages → {output_file}")
        all_data.extend(category_data)

    # Save combined dataset
    combined_file = RAW_DIR / "all_scraped_data.json"
    with open(combined_file, "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)

    logger.info(f"\n{'=' * 60}")
    logger.info(f"✅ WEB SCRAPING COMPLETE")
    logger.info(f"   Total pages scraped: {len(all_data)}")
    logger.info(f"   Total words collected: {sum(d['word_count'] for d in all_data):,}")
    logger.info(f"{'=' * 60}")
    return all_data


# ─── Entry Point ──────────────────────────────────────────────────────

async def run_full_scrape():
    """Run complete scraping pipeline: websites + GitHub"""
    sources = load_sources()

    # Step 1: Scrape websites
    logger.info("🌐 PHASE 1: Scraping QA knowledge websites...")
    await scrape_all_sources()

    # Step 2: Scrape GitHub bug reports
    logger.info("\n🐙 PHASE 2: Scraping GitHub bug reports...")
    github_repos = sources.get("github_repos_for_bugs", [])
    max_issues = int(os.getenv("MAX_GITHUB_ISSUES", 2000))
    scrape_github_issues(github_repos, max_issues=max_issues)

    logger.info("\n🎉 ALL SCRAPING COMPLETE!")


if __name__ == "__main__":
    asyncio.run(run_full_scrape())
