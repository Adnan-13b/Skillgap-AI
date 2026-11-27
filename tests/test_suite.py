# tests/test_suite.py
"""
Comprehensive Automated Test Suite
Verifies:
1. Role taxonomy & skill weights (all 6 roles sum to 100)
2. Document parser & health diagnostics (scanned rejection, DOCX & PDF)
3. Fairness blind scoring & PII redaction (Iso et al., 2025)
4. Grounded quote verification & hallucination prevention (Paper 7 & 13)
5. Skill evidence analysis & implicit inference (Paper 2 & 1)
6. Cross-role gap prioritizer & linchpin synergy (PRD Req 3, Papers 3 & 4)
7. PDF report generation (PRD Req 5)
8. FastAPI End-to-End API routes (/api/roles, /api/analyze, /api/export-pdf)
"""

import io
import json
import asyncio
import pytest
from reportlab.pdfgen import canvas
from docx import Document
from fastapi import UploadFile, HTTPException

from backend.roles_data import ROLES, IMPLICIT_SKILL_INFERENCE, CURATED_LEARNING_RESOURCES
from backend.parser import parse_resume_file, assess_text_health, ParserError
from backend.fairness import redact_pii_and_demographics
from backend.grounded_validator import verify_and_ground_quote
from backend.analyzer import SkillAnalyzer
from backend.prioritizer import Prioritizer
from backend.pdf_generator import generate_pdf_report
from backend.app import app, get_roles, analyze_resume, export_pdf, ExportPdfRequest

def create_sample_pdf(text: str) -> bytes:
    """Helper to generate a PDF in-memory."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 750
    for line in text.split("\n"):
        c.drawString(50, y, line[:90])
        y -= 15
        if y < 50:
            c.showPage()
            y = 750
    c.save()
    return buf.getvalue()

def create_sample_docx(text: str) -> bytes:
    """Helper to generate a DOCX in-memory."""
    doc = Document()
    for line in text.split("\n"):
        if line.strip():
            doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# 1. Role Knowledge Base Tests
def test_roles_taxonomy_completeness():
    assert len(ROLES) == 6, "Expected exactly 6 technical roles as specified in PRD"
    
    expected_roles = [
        "software_engineer", "data_scientist", "ml_engineer",
        "backend_developer", "devops_engineer", "data_engineer"
    ]
    for r in expected_roles:
        assert r in ROLES, f"Role {r} must be defined in taxonomy"
        role = ROLES[r]
        total_weight = sum(s["weight"] for s in role["skills"].values())
        assert total_weight == 100, f"Role {r} skill weights must sum to exactly 100 (got {total_weight})"

def test_implicit_skill_inference_rules():
    assert len(IMPLICIT_SKILL_INFERENCE) >= 5
    for rule in IMPLICIT_SKILL_INFERENCE:
        assert "trigger_keywords" in rule
        assert "implied_skill" in rule
        assert 0.8 <= rule["confidence"] <= 1.0


# 2. Parser & Health Diagnostics Tests
def test_pdf_parsing_success():
    sample_text = (
        "John Doe Software Developer\n"
        "Experience:\n"
        "Developed full-stack web applications using React, Python, and PostgreSQL.\n"
        "Implemented Docker containers and REST APIs with FastAPI.\n" * 5
    )
    pdf_bytes = create_sample_pdf(sample_text)
    extracted, health = parse_resume_file("resume.pdf", pdf_bytes)
    assert "Software Developer" in extracted
    assert health["word_count"] > 25
    assert health["is_healthy"] is True

def test_docx_parsing_success():
    sample_text = (
        "Jane Smith Data Scientist\n"
        "Skills: Python, SQL, Pandas, Scikit-Learn, PyTorch.\n"
        "Experience:\n"
        "Trained machine learning models using Random Forest and XGBoost.\n" * 5
    )
    docx_bytes = create_sample_docx(sample_text)
    extracted, health = parse_resume_file("resume.docx", docx_bytes)
    assert "Data Scientist" in extracted
    assert health["word_count"] > 20

def test_scanned_pdf_rejection_diagnostic():
    # Simulates an image scan where almost no text characters can be extracted
    tiny_text = "1234"
    pdf_bytes = create_sample_pdf(tiny_text)
    with pytest.raises(ParserError) as exc_info:
        parse_resume_file("scanned.pdf", pdf_bytes)
    assert "image-only scan" in exc_info.value.message

def test_oversized_file_rejection():
    fake_huge_bytes = b"0" * (6 * 1024 * 1024)  # 6 MB
    with pytest.raises(ParserError) as exc_info:
        parse_resume_file("huge.pdf", fake_huge_bytes, max_size_bytes=5 * 1024 * 1024)
    assert "exceeds the maximum allowed limit" in exc_info.value.message


# 3. Fairness & Blind Redaction Tests (Iso et al., 2025)
def test_fairness_redaction():
    text = (
        "Candidate Johnathan Davis\n"
        "Email: john.davis@stanford.edu | Phone: (415) 555-0199\n"
        "Graduate from Stanford University and later attended Harvard College.\n"
        "He developed scalable backend services in Python and Go."
    )
    anonymized, summary = redact_pii_and_demographics(text)
    
    assert "john.davis@stanford.edu" not in anonymized
    assert "[EMAIL_REDACTED]" in anonymized
    assert "(415) 555-0199" not in anonymized
    assert "[PHONE_REDACTED]" in anonymized
    assert "Stanford" not in anonymized
    assert "Harvard" not in anonymized
    assert "[INSTITUTION_MASKED]" in anonymized
    assert summary["emails_masked"] == 1
    assert summary["institutions_masked"] >= 2


# 4. Grounded Quote Verification Tests (Paper 7 & 13)
def test_grounded_quote_verification():
    raw_resume = "Developed scalable RESTful API microservices using FastAPI and Docker containers with 99.9% uptime."
    
    # Exact genuine quote
    is_grounded, quote, conf = verify_and_ground_quote(raw_resume, "Developed scalable RESTful API microservices")
    assert is_grounded is True
    assert conf >= 0.95

    # Hallucinated / nonexistent quote
    is_grounded, quote, conf = verify_and_ground_quote(raw_resume, "Led enterprise Kubernetes deployment across 50 nodes")
    assert is_grounded is False
    assert quote is None


# 5. Skill Analysis & Implicit Inference Tests (Paper 2 & 1)
def test_explicit_strong_evidence_rating():
    resume_text = "Architected and deployed production REST API services using FastAPI and PostgreSQL with unit testing in PyTest."
    evals = SkillAnalyzer.analyze_resume_for_roles(resume_text, ["software_engineer"])
    
    fastapi_eval = evals.get("REST API & Web Services")
    assert fastapi_eval is not None
    assert fastapi_eval["rating"] == "Strong"
    assert fastapi_eval["score_factor"] == 1.0
    assert fastapi_eval["grounded"] is True

def test_implicit_skill_inference():
    # Candidate lists PyTorch in a project, but did not explicitly write "Python / Modern Language Core"
    resume_text = "Implemented deep learning models using PyTorch on GPU for semantic image segmentation."
    evals = SkillAnalyzer.analyze_resume_for_roles(resume_text, ["software_engineer"])
    
    python_eval = evals.get("Python / Modern Language Core")
    assert python_eval is not None
    assert python_eval["is_inferred"] is True
    assert python_eval["rating"] == "Partial"
    assert python_eval["inferred_from"] == "pytorch"
    assert "inferred" in python_eval["rationale"].lower()


# 6. Cross-Role Prioritizer & Linchpin Tests (PRD Req 3, Papers 3 & 4)
def test_prioritizer_role_scores_and_linchpin():
    resume_text = (
        "Software developer who built web apps with React and Node.js. "
        "Experience in Git version control and writing automated unit testing."
    )
    # Selected 2 roles: Software Engineer and Backend Developer
    evals = SkillAnalyzer.analyze_resume_for_roles(resume_text, ["software_engineer", "backend_developer"])
    
    role_scores = Prioritizer.calculate_role_scores(["software_engineer", "backend_developer"], evals)
    assert "software_engineer" in role_scores
    assert "backend_developer" in role_scores
    assert 0 <= role_scores["software_engineer"]["match_percentage"] <= 100

    ranked_gaps = Prioritizer.rank_cross_role_gaps(["software_engineer", "backend_developer"], evals)
    assert len(ranked_gaps) > 0

    # Skills needed by both roles (e.g. Containerization / Docker or Database Systems) should have role_count == 2
    linchpins = [g for g in ranked_gaps if g["is_linchpin"]]
    assert len(linchpins) > 0, "Expected at least one cross-role linchpin skill between SWE and Backend Developer"
    assert linchpins[0]["role_count"] == 2
    assert "Linchpin" in linchpins[0]["linchpin_badge"]


# 7. PDF Report Generation Tests (PRD Req 5)
def test_pdf_report_generation():
    resume_text = "Developed REST APIs using FastAPI and PostgreSQL."
    evals = SkillAnalyzer.analyze_resume_for_roles(resume_text, ["software_engineer", "backend_developer"])
    role_scores = Prioritizer.calculate_role_scores(["software_engineer", "backend_developer"], evals)
    ranked_gaps = Prioritizer.rank_cross_role_gaps(["software_engineer", "backend_developer"], evals)

    analysis_data = {
        "filename": "test_resume.pdf",
        "elapsed_seconds": 0.25,
        "role_scores": role_scores,
        "ranked_gaps": ranked_gaps,
        "diagnostics": {"word_count": 120, "redactions": {"emails_masked": 1, "institutions_masked": 1}}
    }

    pdf_bytes = generate_pdf_report(analysis_data)
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF"), "Must be a valid PDF binary file"


# 8. FastAPI End-to-End Endpoint Tests
def test_api_roles_endpoint():
    data = get_roles()
    assert "roles" in data
    assert len(data["roles"]) == 6

def test_api_analyze_endpoint_e2e():
    sample_text = (
        "Alex Dev\n"
        "Technical Skills: Python, SQL, Git, REST APIs, FastAPI.\n"
        "Experience: Developed robust REST APIs in FastAPI with PostgreSQL database integration.\n" * 4
    )
    pdf_bytes = create_sample_pdf(sample_text)
    f = UploadFile(file=io.BytesIO(pdf_bytes), filename="alex_resume.pdf")

    data = analyze_resume(file=f, roles=json.dumps(["software_engineer", "backend_developer"]))
    assert data["success"] is True
    assert data["elapsed_seconds"] < 60.0
    assert "role_scores" in data
    assert "ranked_gaps" in data
    assert len(data["selected_roles"]) == 2
    assert "verdict" in data
    assert "timeline_estimate" in data

def test_api_analyze_role_count_validation():
    # Only 1 role (Requires 2 to 3)
    f = UploadFile(file=io.BytesIO(b"dummy content"), filename="dummy.pdf")
    with pytest.raises(HTTPException) as exc_info:
        analyze_resume(file=f, roles=json.dumps(["software_engineer"]))
    assert exc_info.value.status_code == 400
    assert "2 to 3 roles" in exc_info.value.detail

def test_api_export_pdf_e2e():
    sample_text = "Candidate with Python and SQL experience."
    evals = SkillAnalyzer.analyze_resume_for_roles(sample_text, ["software_engineer", "data_scientist"])
    role_scores = Prioritizer.calculate_role_scores(["software_engineer", "data_scientist"], evals)
    ranked_gaps = Prioritizer.rank_cross_role_gaps(["software_engineer", "data_scientist"], evals)

    req = ExportPdfRequest(
        analysis_data={
            "filename": "candidate.pdf",
            "elapsed_seconds": 0.15,
            "verdict": "Closest fit: Software Engineer (65%).",
            "role_scores": role_scores,
            "ranked_gaps": ranked_gaps,
            "diagnostics": {"word_count": 80, "redactions": {}}
        }
    )

    response = export_pdf(req)
    assert response.status_code == 200
    assert response.media_type == "application/pdf"
    assert response.body.startswith(b"%PDF")


# 9. Evidence Accuracy & New Features Tests (Part 1 & 2)
def test_docker_rejects_loose_images_match():
    # Candidate text contains "realistic images", which should NOT match Docker
    resume_text = "Trained deep learning generative models to synthesize high-resolution realistic images for medical analysis."
    evals = SkillAnalyzer.analyze_resume_for_roles(resume_text, ["software_engineer"])
    docker_eval = evals.get("Containerization (Docker)")
    assert docker_eval is not None
    # Must NOT be Strong, and must not match on "realistic images"
    assert docker_eval["rating"] == "Missing"
    assert docker_eval["quote"] is None

def test_skills_list_only_rates_partial_with_tip():
    resume_text = (
        "Alex Candidate\n"
        "Technical Skills: Python, Docker, PostgreSQL, React, Git\n"
        "Experience:\n"
        "Developed full-stack web application with React and PostgreSQL database.\n"
    )
    # Docker appears ONLY in the skills list, NOT in the project bullet
    evals = SkillAnalyzer.analyze_resume_for_roles(resume_text, ["software_engineer"])
    docker_eval = evals.get("Containerization (Docker)")
    assert docker_eval is not None
    assert docker_eval["rating"] == "Partial"
    assert "listed, no project evidence" in docker_eval["rationale"]
    assert docker_eval["resume_tip"] is not None
    assert "skills list" in docker_eval["resume_tip"]

def test_priority_calculation_tooltip_and_timeline():
    resume_text = "Software developer with basic Python experience."
    evals = SkillAnalyzer.analyze_resume_for_roles(resume_text, ["software_engineer", "backend_developer"])
    ranked_gaps = Prioritizer.rank_cross_role_gaps(["software_engineer", "backend_developer"], evals)
    
    assert len(ranked_gaps) > 0
    top = ranked_gaps[0]
    assert "priority_calculation" in top
    # e.g. "15 pts × 2 roles × 100% gap = 30"
    calc = top["priority_calculation"]
    assert "pts ×" in calc
    assert "% gap = " in calc
    assert top["effort_hours"] > 0
