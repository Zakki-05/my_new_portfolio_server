"""Profile, skills, experience, education, projects endpoints.

Content is served from the knowledge/ directory (JSON files),
keeping the backend stateless for these read-only endpoints.
"""
import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter()
CONTENT_DIR = Path(__file__).parent.parent / "knowledge"


def _load(filename: str) -> dict | list:
    path = CONTENT_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=503, detail=f"Content file {filename} not found")
    return json.loads(path.read_text(encoding="utf-8"))


@router.get("/profile", summary="Get profile information")
async def get_profile():
    return _load("profile.json")


@router.get("/skills", summary="Get skills")
async def get_skills():
    return _load("skills.json")


@router.get("/experience", summary="Get work experience")
async def get_experience():
    return _load("experience.json")


@router.get("/education", summary="Get education")
async def get_education():
    return _load("education.json")


@router.get("/projects", summary="Get all projects")
async def get_projects():
    return _load("projects.json")


@router.get("/projects/{slug}", summary="Get project by slug")
async def get_project(slug: str):
    projects = _load("projects.json")
    for project in projects:
        if project.get("slug") == slug:
            return project
    raise HTTPException(status_code=404, detail=f"Project '{slug}' not found")


@router.get("/certifications", summary="Get certifications")
async def get_certifications():
    # Return empty until verified certificates are provided
    return []


@router.get("/resume", summary="Resume availability status")
async def get_resume():
    resume_path = Path(__file__).parent.parent.parent / "public" / "resume" / "resume.pdf"
    return {
        "available": resume_path.exists(),
        "message": "Resume will be available once the PDF is provided." if not resume_path.exists() else "Resume available for download.",
    }
