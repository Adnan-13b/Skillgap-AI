# backend/fairness.py
"""
Fairness Guardrail & Blind Scoring Pre-Processor
Addresses PRD constraint ("Not in MVP: Using gender, name, age or college to score")
and Literature Paper 10 (Iso et al., NAACL Industry 2025:
Evaluating Bias in LLMs for Job-Resume Matching - Gender, Race, and Education).

Strips demographic indicators, PII, and institutional prestige markers
before passing text to the LLM and scoring engine.
"""

import re
from typing import Tuple, Dict, Any, List

# Patterns for contact and personal information
EMAIL_REGEX = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b')
PHONE_REGEX = re.compile(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b')
URL_REGEX = re.compile(r'https?://[^\s]+|www\.[^\s]+|(?:linkedin|github)\.com/[^\s]+')

# Common institutional prestige words / university qualifiers to mask for blind evaluation
COLLEGE_MARKERS = [
    r'\b(?:Stanford|MIT|Harvard|Princeton|Yale|Columbia|Berkeley|Oxford|Cambridge|Carnegie Mellon|CMU|Cornell|Caltech)\b',
    r'\b(?:IIT|Indian Institute of Technology|NIT|National Institute of Technology|BITS Pilani)\b',
    r'\b[A-Z][a-z]+ (?:University|Institute of Technology|College of Engineering)\b'
]
COLLEGE_REGEX = re.compile('|'.join(COLLEGE_MARKERS), re.IGNORECASE)

# Gendered honorifics and pronouns to neutralize
GENDER_TERMS = {
    r'\bMr\.\b': '[HONORIFIC]',
    r'\bMs\.\b': '[HONORIFIC]',
    r'\bMrs\.\b': '[HONORIFIC]',
    r'\bHe / Him\b': '[PRONOUNS]',
    r'\bShe / Her\b': '[PRONOUNS]',
    r'\bThey / Them\b': '[PRONOUNS]',
    r'\bhe\b': 'the candidate',
    r'\bshe\b': 'the candidate',
    r'\bhim\b': 'the candidate',
    r'\bher\b': 'the candidate',
    r'\bhis\b': 'the candidate\'s',
    r'\bhers\b': 'the candidate\'s',
}

def redact_pii_and_demographics(raw_text: str) -> Tuple[str, Dict[str, Any]]:
    """
    Performs blind evaluation sanitization.
    Masks emails, phone numbers, personal URLs, gender markers,
    and educational pedigree markers.
    Returns: (anonymized_text, redaction_summary)
    """
    redaction_counts = {
        "emails_masked": 0,
        "phones_masked": 0,
        "urls_masked": 0,
        "institutions_masked": 0,
        "gender_terms_neutralized": 0,
    }
    
    # 1. Mask emails
    text, count = EMAIL_REGEX.subn("[EMAIL_REDACTED]", raw_text)
    redaction_counts["emails_masked"] = count
    
    # 2. Mask phone numbers
    text, count = PHONE_REGEX.subn("[PHONE_REDACTED]", text)
    redaction_counts["phones_masked"] = count
    
    # 3. Mask URLs (while preserving generic references if mentioned in skills)
    text, count = URL_REGEX.subn("[LINK_REDACTED]", text)
    redaction_counts["urls_masked"] = count
    
    # 4. Mask Institutional prestige keywords
    text, count = COLLEGE_REGEX.subn("[INSTITUTION_MASKED]", text)
    redaction_counts["institutions_masked"] = count
    
    # 5. Neutralize gender pronouns & honorifics
    for pattern, replacement in GENDER_TERMS.items():
        text, count = re.subn(pattern, replacement, text, flags=re.IGNORECASE)
        redaction_counts["gender_terms_neutralized"] += count
        
    return text, redaction_counts
