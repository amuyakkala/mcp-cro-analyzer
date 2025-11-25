"""
Data structures for CRO analysis
Single responsibility: Define types that flow through the system
"""

from dataclasses import dataclass


@dataclass
class PageMetrics:
    """Quantifiable metrics about a page structure"""
    url: str
    title: str
    h1_present: bool
    cta_count: int
    form_count: int
    form_fields_avg: float
    has_urgency_language: bool
    trust_signal_count: int
    page_word_count: int
    mobile_viewport_present: bool


@dataclass
class CROIssue:
    """Single actionable CRO issue"""
    title: str
    severity: str  # "critical", "high", "medium"
    why_it_matters: str
    recommendation: str
    estimated_impact: str