# backend/pdf_generator.py
"""
PDF Report Generation Engine for SkillGap AI
Uses the flat, minimalistic design palette (no blue, no purple):
- Primary Text: #1A1A1A
- Secondary Text: #6B6B66
- Borders / Lines: #E5E3DC
- Table Header: #FAFAF7
- Strong: #2F6B4F
- Partial: #8A5A00
- Missing: #9B2C2C
"""

import io
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)

def generate_pdf_report(analysis_result: Dict[str, Any]) -> bytes:
    """
    Creates a clean, publication-grade PDF document summarizing the skill gap analysis.
    Returns bytes of the generated PDF.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1A1A1A'),
        fontName='Helvetica-Bold'
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor('#6B6B66'),
    )
    verdict_style = ParagraphStyle(
        'VerdictText',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#1A1A1A'),
        fontName='Helvetica-Bold'
    )
    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1A1A1A'),
        fontName='Helvetica-Bold',
        spaceBefore=10,
        spaceAfter=5
    )
    body_style = ParagraphStyle(
        'TableBody',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#1A1A1A')
    )
    body_bold = ParagraphStyle(
        'TableBodyBold',
        parent=body_style,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor('#1A1A1A')
    )
    quote_style = ParagraphStyle(
        'QuoteText',
        parent=styles['Normal'],
        fontSize=7.5,
        leading=9.5,
        fontName='Courier',
        textColor=colors.HexColor('#6B6B66')
    )
    tip_style = ParagraphStyle(
        'TipText',
        parent=styles['Italic'],
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor('#8A5A00')
    )
    badge_strong = ParagraphStyle('BadgeStrong', parent=body_style, fontName='Helvetica-Bold', textColor=colors.HexColor('#2F6B4F'))
    badge_partial = ParagraphStyle('BadgePartial', parent=body_style, fontName='Helvetica-Bold', textColor=colors.HexColor('#8A5A00'))
    badge_missing = ParagraphStyle('BadgeMissing', parent=body_style, fontName='Helvetica-Bold', textColor=colors.HexColor('#9B2C2C'))

    elements = []

    # Title & Subtitle
    elements.append(Paragraph("SkillGap AI — Career Skill Gap Report", title_style))
    elements.append(Paragraph("Multi-Role Comparative Evaluation, Cross-Role Prioritized Gaps & Roadmap", subtitle_style))
    elements.append(Spacer(1, 8))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#E5E3DC'), spaceAfter=8))

    # Verdict Banner if available
    verdict = analysis_result.get("verdict")
    if verdict:
        verdict_table = Table(
            [[Paragraph(f"<b>Overall Verdict:</b> {verdict}", verdict_style)]],
            colWidths=[540]
        )
        verdict_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FAFAF7')),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#E5E3DC')),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))
        elements.append(verdict_table)
        elements.append(Spacer(1, 10))

    # Data
    role_scores = analysis_result.get("role_scores", {})
    ranked_gaps = analysis_result.get("ranked_gaps", [])

    # 1. Target Role Match Overview
    elements.append(Paragraph("1. Target Role Match Comparison", h2_style))

    role_table_data = [
        [
            Paragraph("Target Role", body_bold),
            Paragraph("Match %", body_bold),
            Paragraph("Earned / Total Weight", body_bold),
            Paragraph("Readiness Assessment", body_bold)
        ]
    ]

    for role_id, rdata in role_scores.items():
        pct = rdata["match_percentage"]
        status = "Competitive Fit" if pct >= 70 else ("Moderate Gap" if pct >= 45 else "Significant Gap")
        role_table_data.append([
            Paragraph(rdata["title"], body_bold),
            Paragraph(f"{pct}%", body_bold),
            Paragraph(f"{rdata['earned_weight']} / {rdata['total_weight']}", body_style),
            Paragraph(status, body_style)
        ])

    role_table = Table(role_table_data, colWidths=[200, 70, 120, 150])
    role_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FAFAF7')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E3DC')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(role_table)
    elements.append(Spacer(1, 12))

    # 2. Prioritized Cross-Role Skill Gaps
    timeline_str = analysis_result.get("timeline_estimate", "")
    sub_title_text = "Ranked by: (Role Weight) × (Roles Needing Skill) × (Deficiency)."
    if timeline_str:
        sub_title_text += f" {timeline_str}."

    elements.append(Paragraph("2. Prioritized Cross-Role Skill Gaps", h2_style))
    elements.append(Paragraph(sub_title_text, subtitle_style))
    elements.append(Spacer(1, 5))

    gap_table_data = [
        [
            Paragraph("Rank", body_bold),
            Paragraph("Skill Name", body_bold),
            Paragraph("Status", body_bold),
            Paragraph("Roles Needing", body_bold),
            Paragraph("Priority Score", body_bold),
            Paragraph("Effort", body_bold)
        ]
    ]

    for gap in ranked_gaps[:8]:
        rating = gap["current_rating"]
        r_style = badge_missing if rating == "Missing" else badge_partial
        roles_str = ", ".join([rn["role_title"].split("(")[0].strip() for rn in gap["roles_needing"]])
        effort_txt = f"{gap.get('effort_hours', 8)} hrs"

        gap_table_data.append([
            Paragraph(f"#{gap['rank']}", body_bold),
            Paragraph(f"{gap['skill']}" + (" (Linchpin)" if gap.get("is_linchpin") else ""), body_bold),
            Paragraph(rating, r_style),
            Paragraph(roles_str, body_style),
            Paragraph(f"{gap['priority_score']}", body_bold),
            Paragraph(effort_txt, body_style)
        ])

    gap_table = Table(gap_table_data, colWidths=[35, 175, 65, 155, 60, 50])
    gap_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FAFAF7')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E3DC')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(gap_table)
    elements.append(Spacer(1, 12))

    # 3. Grounded Evidence Details per Role
    elements.append(Paragraph("3. Detailed Evidence & Quotes by Role", h2_style))
    for role_id, rdata in role_scores.items():
        elements.append(Paragraph(f"<b>Role:</b> {rdata['title']} (Match: {rdata['match_percentage']}%)", body_bold))
        elements.append(Spacer(1, 3))

        evidence_rows = [
            [
                Paragraph("Skill", body_bold),
                Paragraph("Weight", body_bold),
                Paragraph("Rating", body_bold),
                Paragraph("Grounded Quote / Evidence / Resume Tip", body_bold)
            ]
        ]

        for item in rdata["breakdown"]:
            r = item["rating"]
            r_st = badge_strong if r == "Strong" else (badge_partial if r == "Partial" else badge_missing)
            q_text = item["quote"] or "No direct project evidence found."
            if item.get("is_inferred"):
                q_text = f"[Inferred Competency] {q_text}"

            cell_elements = [Paragraph(q_text, quote_style)]
            if item.get("resume_tip"):
                cell_elements.append(Paragraph(f"Tip: {item['resume_tip']}", tip_style))

            evidence_rows.append([
                Paragraph(item["skill"], body_style),
                Paragraph(str(item["weight"]), body_style),
                Paragraph(r, r_st),
                cell_elements
            ])

        ev_table = Table(evidence_rows, colWidths=[130, 45, 55, 310])
        ev_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FAFAF7')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E3DC')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(ev_table)
        elements.append(Spacer(1, 8))

    # 4. Learning Resources & Portfolio Projects
    elements.append(Spacer(1, 4))
    elements.append(Paragraph("4. Learning Roadmap & Practical Mini-Projects", h2_style))
    elements.append(Spacer(1, 4))

    for gap in ranked_gaps[:4]:
        learning = gap.get("learning", {})
        resources = learning.get("resources", [])
        project = learning.get("mini_project", {})
        tip = gap.get("resume_tip")

        proj_block = [
            Paragraph(f"• <b>Priority #{gap['rank']}: {gap['skill']}</b> (Effort: {gap.get('effort_hours', 8)} hrs · Impacts {gap['role_count']} roles)", body_bold),
            Paragraph(f"<b>Mini-Project:</b> {project.get('title', 'Project')} — {project.get('description', '')}", body_style),
            Paragraph(f"<b>Resume Value:</b> {project.get('proof_benefit', '')}", subtitle_style),
        ]
        if tip:
            proj_block.append(Paragraph(f"<b>Resume Tip:</b> {tip}", tip_style))

        for res in resources[:2]:
            proj_block.append(Paragraph(f"Resource: {res.get('title')} ({res.get('type')}) — {res.get('url')}", body_style))
        proj_block.append(Spacer(1, 5))

        elements.append(KeepTogether(proj_block))

    # Fairness Notice Footer
    elements.append(Spacer(1, 8))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#E5E3DC'), spaceAfter=5))
    elements.append(Paragraph(
        "<b>Fairness note:</b> Evaluated using blind scoring. Personal details, demographic markers, "
        "and university names were masked before skill matching to prevent institutional bias.",
        subtitle_style
    ))

    doc.build(elements)
    return buffer.getvalue()
