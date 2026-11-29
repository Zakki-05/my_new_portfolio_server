"""Pydantic request / response schemas."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, EmailStr, Field, field_validator

# ── Contact ────────────────────────────────────────────────────────────

class InquiryType(str, Enum):
    job_opportunity = "job_opportunity"
    freelance_project = "freelance_project"
    collaboration = "collaboration"
    technical_discussion = "technical_discussion"
    general_inquiry = "general_inquiry"


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    subject: str = Field(..., min_length=3, max_length=200)
    inquiry_type: InquiryType = InquiryType.general_inquiry
    message: str = Field(..., min_length=10, max_length=5000)
    honeypot: str = Field(default="", max_length=0)   # Must be empty

    @field_validator("honeypot")
    @classmethod
    def reject_bots(cls, v: str) -> str:
        if v:
            raise ValueError("Bot detected")
        return v


class ContactResponse(BaseModel):
    success: bool
    message: str


# ── Chat ───────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    history: list[dict[str, str]] = Field(default_factory=list, max_length=10)


class ChatResponse(BaseModel):
    response: str
    source: str = "faq"   # "llm" | "faq"


# ── Analytics ──────────────────────────────────────────────────────────

class AnalyticsEventRequest(BaseModel):
    event_type: str = Field(..., max_length=50)
    page_path: str | None = Field(None, max_length=200)
    project_slug: str | None = Field(None, max_length=100)


# ── GitHub ─────────────────────────────────────────────────────────────

class GitHubRepo(BaseModel):
    id: int
    name: str
    description: str | None
    url: str
    stars: int
    forks: int
    language: str | None
    topics: list[str]
    updated_at: str
    is_private: bool = False


class GitHubStats(BaseModel):
    username: str
    name: str
    bio: str
    avatar_url: str
    public_repos: int
    followers: int
    following: int
    total_stars: int
    profile_url: str
    repositories: list[GitHubRepo]


# ── Health ─────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    env: str
    database: str
    timestamp: datetime
