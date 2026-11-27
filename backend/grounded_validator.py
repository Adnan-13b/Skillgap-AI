# backend/grounded_validator.py
"""
Grounded Snippet Verification Engine
Addresses Literature Paper 7 (Pezeshkpour et al., 2023) and
Paper 13 (Khelkhal & Lanasri, 2025) on LLM Hallucination & Black-box Scoring.

Verifies that any evidence quote claimed by the analysis engine
actually appears in the student's raw resume text.
"""

import re
import difflib
from typing import Tuple, Optional

def normalize_text(text: str) -> str:
    """Collapses whitespace and lowercases text for robust matching."""
    text = re.sub(r'\s+', ' ', text)
    return text.strip().lower()

def verify_and_ground_quote(raw_resume_text: str, quoted_snippet: Optional[str]) -> Tuple[bool, Optional[str], float]:
    """
    Checks if `quoted_snippet` is genuinely grounded in `raw_resume_text`.
    Returns: (is_grounded, canonical_quote, match_confidence)
    """
    if not quoted_snippet or quoted_snippet.strip() in ("", "None", "N/A", "Not found"):
        return False, None, 0.0

    normalized_resume = normalize_text(raw_resume_text)
    normalized_quote = normalize_text(quoted_snippet)

    # 1. Exact substring check
    if normalized_quote in normalized_resume:
        return True, quoted_snippet.strip(), 1.0

    # 2. Window-based fuzzy search for minor OCR/line-wrap differences
    quote_len = len(normalized_quote)
    if quote_len < 10:
        return False, None, 0.0

    # Search in sentence chunks of the raw text
    sentences = re.split(r'[.\n\r•\-|]+', raw_resume_text)
    best_match = None
    best_ratio = 0.0

    for sent in sentences:
        s_clean = sent.strip()
        if len(s_clean) < 8:
            continue
        ratio = difflib.SequenceMatcher(None, normalized_quote, normalize_text(s_clean)).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_match = s_clean

    if best_ratio >= 0.75 and best_match:
        return True, best_match, round(best_ratio, 2)

    # If quote cannot be verified in the source text, it is ungrounded / hallucinated
    return False, None, 0.0
