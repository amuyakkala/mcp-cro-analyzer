import asyncio
from typing import Any
import httpx
from src.analyzer import PageAnalyzer, MetricsBuilder
from src.reasoning import CROReasoningEngine
from src.config import FETCH_TIMEOUT
from src.utils import logger, is_valid_url


async def fetch_page(url: str) -> str:
    if not is_valid_url(url):
        raise ValueError(f"Invalid URL format: {url}")
    
    try:
        logger.info(f"Fetching {url}")

        async with httpx.AsyncClient(
            timeout=FETCH_TIMEOUT,
            follow_redirects=True
        ) as client:
            response = await client.get(url)
            response.raise_for_status()

            logger.info(f"Successfully fetched {response.url}")
            return response.text

    except Exception as e:
        logger.error(f"Fetch error for {url}: {e}")
        raise Exception(f"Failed to fetch {url}: {str(e)}")


async def analyze_webpage(url: str) -> dict[str, Any]:
    try:
        logger.info(f"Starting analysis for {url}")

        html = await fetch_page(url)

        page_data = PageAnalyzer.fetch_and_parse(html)
        metrics = MetricsBuilder.build(url, page_data)

        engine = CROReasoningEngine()
        issues = engine.identify_issues(metrics)

        return {
            "url": url,
            "status": "success",
            "metrics": {
                "h1_present": metrics.h1_present,
                "cta_count": metrics.cta_count,
                "form_count": metrics.form_count,
                "avg_form_fields": round(metrics.form_fields_avg, 1),
                "trust_signals": metrics.trust_signal_count,
                "mobile_optimized": metrics.mobile_viewport_present,
                "page_length_words": metrics.page_word_count,
            },
            "issues": [
                {
                    "title": issue.title,
                    "severity": issue.severity,
                    "why": issue.why_it_matters,
                    "fix": issue.recommendation,
                    "impact": issue.estimated_impact,
                }
                for issue in issues
            ],
        }

    except Exception as e:
        logger.error(f"Analysis failed for {url}: {e}")
        return {"url": url, "status": "error", "error": str(e)}


async def batch_analyze(urls: list[str]) -> list[dict[str, Any]]:
    results = []
    for i, url in enumerate(urls, 1):
        logger.info(f"Batch analysis: {i}/{len(urls)}")
        results.append(await analyze_webpage(url))
        await asyncio.sleep(0.5)
    return results


async def analyze_single_url(url: str) -> dict[str, Any]:
    """Public wrapper for single URL analysis (used by MCP server)."""
    return await analyze_webpage(url)


async def analyze_batch(urls: list[str]) -> list[dict[str, Any]]:
    """Public wrapper for batch URL analysis (used by MCP server)."""
    return await batch_analyze(urls)
