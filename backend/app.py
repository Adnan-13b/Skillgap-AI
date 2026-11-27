# backend/app.py
"""
FastAPI Server for SkillGap AI (AI Resume Skill Gap Analyser)
Provides endpoints:
- GET /api/roles: list technical role archetypes
- POST /api/analyze: upload PDF/DOCX (<= 5MB), select 2-3 roles, receive gap report
- POST /api/export-pdf: generate downloadable PDF report
- GET /api/health: service health check
- GET /: serves Page 1 (Analyse)
- GET /report: serves Page 2 (Report / Results)
"""

import time
import json
import math
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response, FileResponse
from pydantic import BaseModel

from backend.config import MAX_FILE_SIZE_BYTES, STATIC_DIR
from backend.roles_data import ROLES
from backend.parser import parse_resume_file, ParserError
from backend.fairness import redact_pii_and_demographics
from backend.analyzer import SkillAnalyzer
from backend.prioritizer import Prioritizer
from backend.pdf_generator import generate_pdf_report

app = FastAPI(
    title="SkillGap AI",
    description="Multi-role resume skill gap analysis, cross-role prioritization, and learning roadmap generator.",
    version="1.0.0"
)

# Enable CORS for local client development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "SkillGap AI",
        "roles_available": len(ROLES)
    }

@app.get("/api/roles")
def get_roles():
    """
    Returns the fixed list of 6 technical roles with required skills,
    weights, categories, effort hours, and descriptions.
    """
    roles_list = []
    for role_id, rdata in ROLES.items():
        roles_list.append({
            "id": role_id,
            "title": rdata["title"],
            "icon": rdata["icon"],
            "description": rdata["description"],
            "skills": [
                {
                    "name": sname,
                    "weight": smeta["weight"],
                    "category": smeta.get("category", "General"),
                    "effort_hours": smeta.get("effort_hours", 8)
                }
                for sname, smeta in rdata["skills"].items()
            ]
        })
    return {"roles": roles_list}

@app.post("/api/analyze")
def analyze_resume(
    file: UploadFile = File(...),
    roles: str = Form(...),  # JSON string of role ids, e.g. '["software_engineer", "data_scientist"]'
    hours_per_week: int = Form(5)
):
    """
    Main Analysis Endpoint:
    1. Validates and parses uploaded PDF / DOCX resume up to 5MB.
    2. Runs extraction health check to catch image-only scans or corrupt files.
    3. Runs blind evaluation masking personal details and university names.
    4. Evaluates evidence for skills across chosen 2-3 roles as Strong, Partial, or Missing.
    5. Calculates individual role match scores.
    6. Ranks gaps by role weight multiplied by roles needing skill and deficiency depth.
    7. Attaches curated learning resources, mini-projects, effort hours, and timeline estimate.
    """
    start_time = time.time()

    # Parse selected roles
    try:
        selected_role_ids = json.loads(roles)
        if not isinstance(selected_role_ids, list):
            raise ValueError()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid roles parameter. Expected a JSON array of role IDs.")

    if len(selected_role_ids) < 2 or len(selected_role_ids) > 3:
        raise HTTPException(
            status_code=400,
            detail=f"Please select 2 to 3 roles for comparison. You selected {len(selected_role_ids)}."
        )

    for rid in selected_role_ids:
        if rid not in ROLES:
            raise HTTPException(status_code=400, detail=f"Unrecognized role ID: '{rid}'.")

    # Read and validate file bytes
    if hasattr(file, "file") and hasattr(file.file, "read"):
        file_bytes = file.file.read()
    elif hasattr(file, "read"):
        file_bytes = file.read()
    else:
        file_bytes = b""

    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        raw_text, diagnostics = parse_resume_file(
            file.filename or "resume.pdf",
            file_bytes,
            max_size_bytes=MAX_FILE_SIZE_BYTES
        )
    except ParserError as pe:
        raise HTTPException(status_code=422, detail=pe.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected parsing error: {str(e)}")

    # Blind Pre-Processing
    anonymized_text, redaction_summary = redact_pii_and_demographics(raw_text)

    # Skill Evidence Analysis (Grounded + Implicit Inference + Resume Tips)
    skill_evaluations = SkillAnalyzer.analyze_resume_for_roles(
        resume_text=anonymized_text,
        selected_role_ids=selected_role_ids
    )

    # Multi-Role Scoring
    role_scores = Prioritizer.calculate_role_scores(
        selected_role_ids=selected_role_ids,
        skill_evaluations=skill_evaluations
    )

    # Cross-Role Synergistic Gap Prioritization
    ranked_gaps = Prioritizer.rank_cross_role_gaps(
        selected_role_ids=selected_role_ids,
        skill_evaluations=skill_evaluations
    )

    # Generate Verdict Banner (Part 2 Feature 1)
    sorted_roles = sorted(role_scores.values(), key=lambda r: r["match_percentage"], reverse=True)
    best_role = sorted_roles[0] if sorted_roles else None

    top_linchpins = [g for g in ranked_gaps if g.get("is_linchpin")]
    key_gap = top_linchpins[0] if top_linchpins else (ranked_gaps[0] if ranked_gaps else None)

    if best_role and key_gap:
        best_pct = int(round(best_role["match_percentage"]))
        if key_gap.get("is_linchpin"):
            verdict = (
                f"Closest fit: {best_role['title']} ({best_pct}%). "
                f"Learning {key_gap['skill']} first unlocks {key_gap['role_count']} of your {len(selected_role_ids)} roles."
            )
        else:
            verdict = (
                f"Closest fit: {best_role['title']} ({best_pct}%). "
                f"Addressing {key_gap['skill']} gives the highest immediate gain across your target roles."
            )
    elif best_role:
        best_pct = int(round(best_role["match_percentage"]))
        verdict = f"Closest fit: {best_role['title']} ({best_pct}%). Resume is well-aligned with selected roles."
    else:
        verdict = "Analysis complete."

    # Normalize hours_per_week if default Form parameter is passed in direct calls
    if not isinstance(hours_per_week, int):
        try:
            hours_per_week = int(getattr(hours_per_week, "default", 5))
        except Exception:
            hours_per_week = 5

    # Timeline Estimate (Part 2 Feature 3)
    top_gaps_for_estimate = ranked_gaps[:5]
    total_effort_hours = sum(g.get("effort_hours", 8) for g in top_gaps_for_estimate)
    effective_hrs = max(1, hours_per_week)
    estimated_weeks = max(1, math.ceil(total_effort_hours / effective_hrs))
    gap_count_str = f"top {len(top_gaps_for_estimate)} gaps" if len(top_gaps_for_estimate) > 1 else "top gap"
    timeline_estimate = f"About {estimated_weeks} weeks to cover your {gap_count_str} at {hours_per_week} hrs/week (Estimate)"

    elapsed_seconds = round(time.time() - start_time, 2)

    return {
        "success": True,
        "filename": file.filename,
        "elapsed_seconds": elapsed_seconds,
        "selected_roles": selected_role_ids,
        "hours_per_week": hours_per_week,
        "verdict": verdict,
        "timeline_estimate": timeline_estimate,
        "total_effort_hours": total_effort_hours,
        "estimated_weeks": estimated_weeks,
        "diagnostics": {
            **diagnostics,
            "redactions": redaction_summary
        },
        "role_scores": role_scores,
        "ranked_gaps": ranked_gaps,
        "total_gaps": len(ranked_gaps),
        "skill_evaluations": skill_evaluations
    }

class ExportPdfRequest(BaseModel):
    analysis_data: dict

@app.post("/api/export-pdf")
def export_pdf(request: ExportPdfRequest):
    """
    Generates and downloads a clean PDF report using flat minimalistic styling.
    """
    try:
        pdf_bytes = generate_pdf_report(request.analysis_data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=SkillGap_AI_Report.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")

# Mount static files directory if it exists
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/")
def serve_index():
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "SkillGap AI is running. Access /docs for API documentation."}

@app.get("/report")
def serve_report():
    report_path = STATIC_DIR / "report.html"
    if report_path.exists():
        return FileResponse(str(report_path))
    return FileResponse(str(STATIC_DIR / "index.html"))

@app.get("/styles.css")
def serve_styles_css():
    return FileResponse(str(STATIC_DIR / "styles.css"))

@app.get("/app.js")
def serve_app_js():
    return FileResponse(str(STATIC_DIR / "app.js"))

@app.get("/report.js")
def serve_report_js():
    return FileResponse(str(STATIC_DIR / "report.js"))
