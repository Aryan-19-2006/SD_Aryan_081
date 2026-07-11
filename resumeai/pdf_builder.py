"""
MODULE 18: Resume Builder — PDF generation via ReportLab

Pulls data live from User / JobSeekerProfile / Project / ResumeBuilderProfile
at generation time rather than storing a duplicate copy, so editing your
profile always produces an up-to-date PDF.

ReportLab is optional at import time (like pdfplumber/spaCy in
extraction.py) — if it's not installed, generate_resume_pdf raises a clear
ResumeBuilderError telling the user what to pip install, rather than
crashing the whole app at startup.
"""

from io import BytesIO

try:
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
except ImportError:
    LETTER = colors = getSampleStyleSheet = ParagraphStyle = inch = None
    SimpleDocTemplate = Paragraph = Spacer = HRFlowable = None


class ResumeBuilderError(Exception):
    pass


ACCENT_COLORS = {
    "modern": "#2455E6",   # matches this project's --cb-primary
    "classic": "#1a1a1a",
}


def generate_resume_pdf(user, projects, template_slug="modern") -> BytesIO:
    """
    Builds a resume PDF and returns it as an in-memory BytesIO buffer, ready
    to hand to an HttpResponse.
    """
    if SimpleDocTemplate is None:
        raise ResumeBuilderError(
            "Resume Builder requires the 'reportlab' package. Install with: pip install reportlab"
        )

    profile = user.jobseeker_profile
    builder_profile = getattr(user, "resume_builder_profile", None)
    accent = colors.HexColor(ACCENT_COLORS.get(template_slug, ACCENT_COLORS["modern"]))

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=LETTER,
        topMargin=0.6 * inch, bottomMargin=0.6 * inch,
        leftMargin=0.7 * inch, rightMargin=0.7 * inch,
    )

    styles = getSampleStyleSheet()
    name_style = ParagraphStyle("Name", parent=styles["Title"], fontSize=22, textColor=accent, spaceAfter=2)
    contact_style = ParagraphStyle("Contact", parent=styles["Normal"], fontSize=9, textColor=colors.grey)
    section_style = ParagraphStyle(
        "Section", parent=styles["Heading2"], fontSize=12, textColor=accent,
        spaceBefore=14, spaceAfter=4,
    )
    body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, leading=14)

    story = []

    # -- Header --------------------------------------------------------
    full_name = user.get_full_name() or user.email
    story.append(Paragraph(full_name, name_style))
    contact_parts = [user.email]
    if user.phone:
        contact_parts.append(user.phone)
    if profile.location:
        contact_parts.append(profile.location)
    story.append(Paragraph(" &nbsp;|&nbsp; ".join(contact_parts), contact_style))
    story.append(HRFlowable(width="100%", thickness=1, color=accent, spaceBefore=8, spaceAfter=4))

    # -- Summary ---------------------------------------------------------
    summary_text = builder_profile.summary if builder_profile and builder_profile.summary else profile.bio
    if summary_text:
        story.append(Paragraph("SUMMARY", section_style))
        story.append(Paragraph(summary_text, body_style))

    # -- Skills ------------------------------------------------------------
    if profile.skills:
        story.append(Paragraph("SKILLS", section_style))
        story.append(Paragraph(", ".join(profile.skills_list), body_style))

    # -- Experience --------------------------------------------------------
    if profile.experience_years:
        story.append(Paragraph("EXPERIENCE", section_style))
        story.append(Paragraph(f"{profile.experience_years} years of professional experience.", body_style))

    # -- Education -----------------------------------------------------
    if profile.education:
        story.append(Paragraph("EDUCATION", section_style))
        for line in profile.education.splitlines():
            if line.strip():
                story.append(Paragraph(line.strip(), body_style))

    # -- Projects ------------------------------------------------------
    if projects:
        story.append(Paragraph("PROJECTS", section_style))
        for project in projects:
            title_line = f"<b>{project.title}</b>"
            if project.link:
                title_line += f' &mdash; <a href="{project.link}" color="{ACCENT_COLORS.get(template_slug, "#2455E6")}">{project.link}</a>'
            story.append(Paragraph(title_line, body_style))
            if project.description:
                story.append(Paragraph(project.description, body_style))
            if project.tech_list:
                story.append(Paragraph(f"<i>{', '.join(project.tech_list)}</i>", body_style))
            story.append(Spacer(1, 6))

    doc.build(story)
    buffer.seek(0)
    return buffer
