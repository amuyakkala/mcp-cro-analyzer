import json
from ollama import Client
from src.metrics import PageMetrics, CROIssue
from src.config import OLLAMA_HOST, OLLAMA_MODEL
from src.utils import logger, safe_json_parse


class CROReasoningEngine:
    def __init__(self):
        try:
            self.client = Client(host=OLLAMA_HOST)
            logger.info(f"✓ Ollama client initialized on {OLLAMA_HOST}")
        except Exception as e:
            logger.error(f"Failed to initialize Ollama client: {e}")
            raise

    def identify_issues(self, metrics: PageMetrics) -> list[CROIssue]:
        description = f"""
url: {metrics.url}
title: {metrics.title}
h1_present: {metrics.h1_present}
cta_count: {metrics.cta_count}
form_count: {metrics.form_count}
avg_form_fields: {metrics.form_fields_avg:.1f}
trust_signals: {metrics.trust_signal_count}
page_length_words: {metrics.page_word_count}
mobile_optimized: {metrics.mobile_viewport_present}
"""

        # JSON-safe prompt (all braces escaped)
        prompt = f"""
You MUST output ONLY a JSON array. Nothing else.

STRICT RULES:
- No text before or after the JSON.
- No explanations, comments, markdown, or preambles.
- All keys and values MUST be quoted strings.
- EXACTLY 3 items.
- Titles must NOT contain colons or commas.
- Severity must be: "critical", "high", or "medium".

Analyze ONLY the metrics below:

{description}

Return EXACTLY this JSON structure:

[
  {{
    "title": "Issue title without colons",
    "severity": "high",
    "why_it_matters": "One sentence explanation of business impact",
    "recommendation": "Specific actionable fix for this issue",
    "estimated_impact": "X-Y%"
  }},
  {{
    "title": "Second issue",
    "severity": "medium",
    "why_it_matters": "One sentence explanation",
    "recommendation": "Specific action",
    "estimated_impact": "X-Y%"
  }},
  {{
    "title": "Third issue",
    "severity": "medium",
    "why_it_matters": "One sentence explanation",
    "recommendation": "Specific action",
    "estimated_impact": "X-Y%"
  }}
]

Start response with '[' and end with ']'.
Output ONLY the JSON array.
"""

        try:
            logger.info(f"Analyzing {metrics.url} with {OLLAMA_MODEL}")
            response = self.client.chat(
                model=OLLAMA_MODEL,
                messages=[{"role": "user", "content": prompt}],
            )
            raw = response["message"]["content"].strip()
            logger.info(f"AI analysis complete for {metrics.url}")
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            return self._default_error()

        try:
            parsed = safe_json_parse(raw)

            if not isinstance(parsed, list):
                return self._default_error()

            if len(parsed) != 3:
                parsed = parsed[:3]

            required = {"title", "severity", "why_it_matters", "recommendation", "estimated_impact"}
            issues = []

            for item in parsed:
                if not isinstance(item, dict):
                    continue

                if not required.issubset(item.keys()):
                    continue

                sev = item.get("severity", "").lower()
                if sev not in ["critical", "high", "medium"]:
                    sev = "medium"

                clean = {
                    "title": str(item["title"]).strip(),
                    "severity": sev,
                    "why_it_matters": str(item["why_it_matters"]).strip(),
                    "recommendation": str(item["recommendation"]).strip(),
                    "estimated_impact": str(item["estimated_impact"]).strip(),
                }

                if clean["title"]:
                    issues.append(CROIssue(**clean))

            if issues:
                return issues

            return self._default_error()

        except Exception:
            logger.error("JSON parsing failed.")
            return self._default_error()

    def _default_error(self):
        return [
            CROIssue(
                title="Unable to analyze page",
                severity="medium",
                why_it_matters="The AI returned invalid JSON",
                recommendation="Retry or adjust prompt",
                estimated_impact="Unknown",
            )
        ]
