from typing import Any, List
from bs4 import BeautifulSoup
from src.metrics import PageMetrics
from src.utils import logger

CTA_KEYWORDS = [
    "get started", "start now", "sign up", "contact sales", "buy",
    "try", "join", "learn more", "book", "schedule", "subscribe",
    "start free", "continue", "explore", "pricing", "demo"
]

CTA_CLASS_HINTS = [
    "button", "btn", "cta", "primary", "action"
]

NAV_EXCLUDE = ["login", "log in", "sign in", "menu", "account", "language"]


def is_cta(tag) -> bool:
    text = (tag.get_text() or "").strip().lower()
    if not text:
        return False
    if any(n in text for n in NAV_EXCLUDE):
        return False
    if any(k in text for k in CTA_KEYWORDS):
        return True
    if tag.name in ["button", "input"] and tag.get("type") in ["submit", "button"]:
        return True
    if tag.get("role") == "button":
        return True
    class_attr = " ".join(tag.get("class", [])).lower()
    if any(c in class_attr for c in CTA_CLASS_HINTS):
        return True
    return False


def detect_form_elements(soup: BeautifulSoup) -> List[Any]:
    forms = soup.find_all("form")
    reactive_inputs = soup.find_all(["input", "textarea", "select"])
    if len(forms) == 0 and len(reactive_inputs) > 0:
        return reactive_inputs
    return forms


class PageAnalyzer:
    @staticmethod
    def fetch_and_parse(html: str) -> dict[str, Any]:
        try:
            soup = BeautifulSoup(html, "html.parser")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()

            text = soup.get_text(" ", strip=True).lower()
            tags = soup.find_all(["a", "button", "input", "div", "span"])
            ctas = [t for t in tags if is_cta(t)]

            form_elements = detect_form_elements(soup)
            total_fields = sum(
                len(f.find_all(["input", "textarea", "select"]))
                for f in soup.find_all("form")
            )

            return {
                "title": soup.title.string if soup.title else "",
                "h1_present": bool(soup.find("h1")),
                "cta_count": len(ctas),
                "forms": len(form_elements),
                "form_fields": total_fields,
                "trust_signals": sum(
                    1 for w in [
                        "secure", "trusted", "verified", "certified",
                        "guarantee", "money back", "ssl", "protected"
                    ] if w in text
                ),
                "mobile_viewport": bool(soup.find("meta", {"name": "viewport"})),
                "word_count": len(text.split()),
            }

        except Exception as e:
            logger.error(f"Parsing error: {e}")
            raise


class MetricsBuilder:
    @staticmethod
    def build(url: str, data: dict[str, Any]) -> PageMetrics:
        form_count = data["forms"]
        avg_fields = (data["form_fields"] / form_count) if form_count > 0 else 0

        return PageMetrics(
            url=url,
            title=data["title"],
            h1_present=data["h1_present"],
            cta_count=data["cta_count"],
            form_count=form_count,
            form_fields_avg=avg_fields,
            has_urgency_language=False,
            trust_signal_count=data["trust_signals"],
            page_word_count=data["word_count"],
            mobile_viewport_present=data["mobile_viewport"],
        )
