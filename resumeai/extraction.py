"""
MODULE 10: Resume Analyzer — extraction engine

Pipeline: file -> raw text -> structured fields (name, email, phone, skills,
education, experience).

Dependency handling: pdfplumber / PyPDF2 / spaCy are optional at import
time. If they aren't installed yet, functions raise a clear
`ResumeParsingError` telling the user exactly what to `pip install`,
instead of crashing the whole app at startup. This matches this project's
running theme of degrading gracefully instead of hard-failing.
"""

import os
import re
from typing import Optional

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    import spacy
    try:
        _NLP = spacy.load("en_core_web_sm")
    except OSError:
        # Model not downloaded yet (`python -m spacy download en_core_web_sm`)
        _NLP = None
except ImportError:
    spacy = None
    _NLP = None


class ResumeParsingError(Exception):
    pass


# ---------------------------------------------------------------------------
# Text extraction
# ---------------------------------------------------------------------------
def extract_text(file_field) -> str:
    """
    Extracts raw text from a Django FileField. Currently supports PDF
    (pdfplumber, falling back to PyPDF2). DOC/DOCX resumes are accepted for
    upload elsewhere in the app but text extraction here is PDF-only for
    now — ask the user to upload a PDF version for analysis.
    """
    name = file_field.name.lower()
    if not name.endswith(".pdf"):
        raise ResumeParsingError(
            "Resume analysis currently supports PDF files only. "
            "Please upload a PDF version of your resume to analyze it."
        )

    if pdfplumber is None and PyPDF2 is None:
        raise ResumeParsingError(
            "Resume analysis requires the 'pdfplumber' or 'PyPDF2' package. "
            "Install with: pip install pdfplumber PyPDF2"
        )

    file_field.seek(0)

    if pdfplumber is not None:
        text_parts = []
        with pdfplumber.open(file_field) as pdf:
            for page in pdf.pages:
                text_parts.append(page.extract_text() or "")
        text = "\n".join(text_parts)
        if text.strip():
            return text

    # Fallback (or pdfplumber returned nothing useful)
    if PyPDF2 is not None:
        file_field.seek(0)
        reader = PyPDF2.PdfReader(file_field)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    raise ResumeParsingError("Could not extract text from this PDF.")


# ---------------------------------------------------------------------------
# Field extraction — regex + curated keyword heuristics
# ---------------------------------------------------------------------------
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(\+?\d[\d\-\s]{8,14}\d)")
EXPERIENCE_YEARS_RE = re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)", re.IGNORECASE)

EDUCATION_KEYWORDS = [
    "b.tech", "b.e.", "bachelor", "m.tech", "m.e.", "master", "mba", "phd",
    "b.sc", "m.sc", "diploma", "university", "college", "institute", "degree",
]

SECTION_HEADERS = ["experience", "work experience", "employment", "professional experience"]

# Curated, extensible list — matches this student's own stack plus common
# industry skills, so the demo has good recall out of the box.
SKILL_KEYWORDS = [
    "python", "java", "c++", "c#", "javascript", "typescript", "html", "css",
    "django", "flask", "fastapi", "react", "angular", "vue", "node.js", "express",
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "redis",
    "git", "github", "docker", "kubernetes", "aws", "azure", "gcp",
    "machine learning", "deep learning", "nlp", "data analysis", "pandas",
    "numpy", "tensorflow", "pytorch", "scikit-learn",
    "bootstrap", "tailwind", "rest api", "graphql", "linux", "bash",
    "agile", "scrum", "ci/cd", "jenkins", "leetcode", "dsa",
    "communication", "leadership", "problem solving",
]


def extract_email(text: str) -> str:
    match = EMAIL_RE.search(text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    for match in PHONE_RE.finditer(text):
        digits = re.sub(r"\D", "", match.group(0))
        if 10 <= len(digits) <= 13:
            return match.group(0).strip()
    return ""


def extract_name(text: str) -> str:
    """Prefers spaCy NER on the resume header; falls back to the first
    non-empty line if spaCy isn't available or finds nothing."""
    header = text[:400]

    if _NLP is not None:
        doc = _NLP(header)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text.strip()

    for line in text.splitlines():
        line = line.strip()
        if line and "@" not in line and not any(ch.isdigit() for ch in line) and len(line.split()) <= 5:
            return line
    return ""


def extract_skills(text: str) -> list:
    lower = text.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        pattern = r"(?<![\w.])" + re.escape(skill) + r"(?![\w])"
        if re.search(pattern, lower):
            found.append(skill.title() if " " not in skill else skill.title())
    return found


def extract_education(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    matches = [
        ln for ln in lines
        if any(keyword in ln.lower() for keyword in EDUCATION_KEYWORDS)
    ]
    return "\n".join(matches[:6])  # cap to avoid pulling in unrelated content


def extract_experience_section(text: str) -> str:
    lines = text.splitlines()
    collecting = False
    collected = []
    for line in lines:
        stripped = line.strip().lower()
        if any(stripped.startswith(h) for h in SECTION_HEADERS):
            collecting = True
            continue
        if collecting and stripped in ("education", "skills", "projects", "certifications"):
            break
        if collecting and line.strip():
            collected.append(line.strip())
    return "\n".join(collected[:15])


def extract_experience_years(text: str) -> Optional[float]:
    matches = EXPERIENCE_YEARS_RE.findall(text)
    if not matches:
        return None
    return max(float(m) for m in matches)


def analyze_resume_text(text: str) -> dict:
    """Runs the full extraction pipeline and returns a flat dict of fields."""
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience": extract_experience_section(text),
        "experience_years": extract_experience_years(text),
    }
