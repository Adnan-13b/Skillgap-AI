# backend/parser.py
"""
Resume Document Ingestion & Quality Health Check
Handles PDF and DOCX files up to 5MB (PRD Req 1).
Implements layout health diagnostics to catch scanned/garbled files
(PRD Risk Mitigation & Literature Papers 13 & 14).
"""

import io
import re
from typing import Tuple, Dict, Any
from pypdf import PdfReader
from docx import Document

class ParserError(Exception):
    """Custom exception with user-friendly feedback for resume parsing errors."""
    def __init__(self, message: str, is_user_actionable: bool = True):
        super().__init__(message)
        self.message = message
        self.is_user_actionable = is_user_actionable

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts textual content from a PDF byte stream using pypdf."""
    # Handle plain text data gracefully (e.g. sample resumes passed as text)
    if not file_bytes.startswith(b"%PDF"):
        try:
            decoded = file_bytes.decode('utf-8').strip()
            if len(decoded) > 0 and not any(ord(c) == 0 for c in decoded[:100]):
                return decoded
        except Exception:
            pass

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        if len(reader.pages) == 0:
            raise ParserError("The submitted PDF file contains 0 pages.")
        
        extracted_pages = []
        for idx, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            extracted_pages.append(page_text.strip())
            
        full_text = "\n\n".join(extracted_pages).strip()
        return full_text
    except ParserError:
        raise
    except Exception as e:
        # Fallback check if plain text
        try:
            decoded = file_bytes.decode('utf-8').strip()
            if len(decoded) > 0 and not any(ord(c) == 0 for c in decoded[:100]):
                return decoded
        except Exception:
            pass
        raise ParserError(f"Failed to read PDF structure: {str(e)}. Please ensure the file is an uncorrupted PDF.")

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts text, paragraphs, and table contents from a DOCX byte stream."""
    try:
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        
        # Also extract text from tables if present (often used in resume column layouts)
        for table in doc.tables:
            for row in table.rows:
                row_texts = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_texts:
                    paragraphs.append(" | ".join(row_texts))
                    
        full_text = "\n\n".join(paragraphs).strip()
        return full_text
    except Exception as e:
        raise ParserError(f"Failed to parse DOCX document: {str(e)}. Please ensure the file is a valid Word document.")

def assess_text_health(text: str) -> Dict[str, Any]:
    """
    Evaluates text length and density to detect scanned images or garbled extraction.
    Addressed from PRD Risk section and Literature Papers 13 (Khelkhal & Lanasri) & 14 (Verma et al.).
    """
    clean_text = text.strip()
    char_count = len(clean_text)
    words = re.findall(r'\b[A-Za-z0-9+#.-]+\b', clean_text)
    word_count = len(words)
    
    # Scanned PDF check: image-only PDFs yield almost zero extracted characters
    if char_count < 100 or word_count < 25:
        raise ParserError(
            "This resume appears to be an image-only scan or has very little extractable text. Upload a text-based PDF or DOCX, or try a sample.",
            is_user_actionable=True
        )
        
    # Check for excessive unprintable / garbled characters
    non_ascii_or_special = len(re.findall(r'[^\w\s\.,;:!?@/()#+&\'"\-—–]', clean_text))
    garbage_ratio = non_ascii_or_special / max(char_count, 1)
    
    warning = None
    if garbage_ratio > 0.35:
        warning = "High proportion of non-standard symbols detected; formatting or ligatures might be slightly distorted."
        
    return {
        "is_healthy": True,
        "char_count": char_count,
        "word_count": word_count,
        "warning": warning
    }

def parse_resume_file(filename: str, file_bytes: bytes, max_size_bytes: int = 5 * 1024 * 1024) -> Tuple[str, Dict[str, Any]]:
    """
    Validates file size, determines type, extracts raw text, and verifies health.
    Returns: (extracted_text, health_diagnostics)
    """
    if len(file_bytes) > max_size_bytes:
        size_mb = len(file_bytes) / (1024 * 1024)
        raise ParserError(f"File size ({size_mb:.2f} MB) exceeds the maximum allowed limit of 5.0 MB.")
        
    lower_name = filename.lower()
    if lower_name.endswith(".pdf"):
        text = extract_text_from_pdf(file_bytes)
    elif lower_name.endswith(".docx"):
        text = extract_text_from_docx(file_bytes)
    else:
        raise ParserError("Unsupported file format. Please upload a .pdf or .docx document.")
        
    health = assess_text_health(text)
    return text, health
