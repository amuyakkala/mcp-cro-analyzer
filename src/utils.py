"""
Helper utilities: logging, JSON safety, URL validation
"""

import re
import json
import logging
from typing import Any

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def is_valid_url(url: str) -> bool:
    """Validate URL format"""
    url_pattern = re.compile(
        r'^https?://'  
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  
        r'localhost|' 
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  
        r'(?::\d+)?'  
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return url_pattern.match(url) is not None


def safe_json_encode(obj: Any) -> str:
    """Safely encode object to JSON, handling edge cases"""
    try:
        return json.dumps(obj, default=str, indent=2)
    except Exception as e:
        logger.error(f"JSON encoding error: {e}")
        return json.dumps({"error": f"Serialization failed: {str(e)}"})


def safe_json_parse(text: str) -> dict:
    """Safely parse JSON from text, handling malformed input"""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        try:
            json_start = text.find('{')
            json_end = text.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                return json.loads(text[json_start:json_end])
        except:
            pass
    
    logger.warning(f"Could not parse JSON from: {text[:100]}")
    return {"error": "Could not parse JSON response"}


def log_analysis(url: str, status: str, message: str = ""):
    """Log analysis events"""
    if message:
        logger.info(f"[{status}] {url} - {message}")
    else:
        logger.info(f"[{status}] {url}")