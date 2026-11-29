"""GitHub integration with caching."""
from datetime import UTC, datetime, timedelta

import httpx
from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()

# In-memory cache as fallback when DB is unavailable
_mem_cache: dict[str, tuple[dict, datetime]] = {}

STATIC_FALLBACK = {
    "username": "Zakki-05",
    "name": "Mohammad Zakki Adnaan P",
    "bio": "Python Backend Developer | Full Stack Developer",
    "avatar_url": "",
    "public_repos": 10,
    "followers": 0,
    "following": 0,
    "total_stars": 0,
    "profile_url": "https://github.com/Zakki-05",
    "repositories": [
        {
            "id": 1, "name": "Nexora_Technologies_UI",
            "description": "Employee Management System Frontend (React + TypeScript)",
            "url": "https://github.com/Zakki-05/Nexora_Technologies_UI",
            "stars": 0, "forks": 0, "language": "TypeScript",
            "topics": ["react", "typescript"], "updated_at": "2026-11", "is_private": False
        },
        {
            "id": 2, "name": "Nexora_Technologies_Server",
            "description": "Employee Management System Backend (FastAPI + PostgreSQL)",
            "url": "https://github.com/Zakki-05/Nexora_Technologies_Server",
            "stars": 0, "forks": 0, "language": "Python",
            "topics": ["fastapi", "postgresql"], "updated_at": "2026-11", "is_private": False
        },
        {
            "id": 3, "name": "local-problems-reporter",
            "description": "Pernambut Hub — Community Problem Reporting Platform",
            "url": "https://github.com/Zakki-05/local-problems-reporter",
            "stars": 0, "forks": 0, "language": "Python",
            "topics": ["community"], "updated_at": "2026-10", "is_private": False
        },
        {
            "id": 4, "name": "JobFlow-Frontend",
            "description": "Job Application Tracking Platform Frontend",
            "url": "https://github.com/Zakki-05/JobFlow-Frontend",
            "stars": 0, "forks": 0, "language": "JavaScript",
            "topics": ["react"], "updated_at": "2026-09", "is_private": False
        },
        {
            "id": 5, "name": "pernambut-connect-ui",
            "description": "Pernambut Connect Community Platform Frontend",
            "url": "https://github.com/Zakki-05/pernambut-connect-ui",
            "stars": 0, "forks": 0, "language": "TypeScript",
            "topics": ["community", "react"], "updated_at": "2026-08", "is_private": False
        },
        {
            "id": 6, "name": "shoes",
            "description": "Shoes website — Frontend practice project",
            "url": "https://github.com/Zakki-05/shoes",
            "stars": 0, "forks": 0, "language": "HTML",
            "topics": ["frontend", "html"], "updated_at": "2026-07", "is_private": False
        },
    ],
}


async def _fetch_github() -> dict:
    """Fetch live GitHub data; falls back to static on error."""
    headers = {"Accept": "application/vnd.github.v3+json"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"

    username = settings.github_username
    async with httpx.AsyncClient(timeout=10.0) as client:
        user_res = await client.get(f"https://api.github.com/users/{username}", headers=headers)
        repos_res = await client.get(
            f"https://api.github.com/users/{username}/repos?sort=updated&per_page=6",
            headers=headers,
        )

    if user_res.status_code != 200 or repos_res.status_code != 200:
        return STATIC_FALLBACK

    user = user_res.json()
    repos_raw = repos_res.json()

    if not isinstance(repos_raw, list):
        return STATIC_FALLBACK

    repos = [
        {
            "id": r["id"],
            "name": r["name"],
            "description": r.get("description") or "",
            "url": r["html_url"],
            "stars": r["stargazers_count"],
            "forks": r["forks_count"],
            "language": r.get("language"),
            "topics": r.get("topics", []),
            "updated_at": r["updated_at"],
            "is_private": r["private"],
        }
        for r in repos_raw
        if not r["private"]
    ]

    total_stars = sum(r["stars"] for r in repos)

    return {
        "username": user["login"],
        "name": user.get("name") or user["login"],
        "bio": user.get("bio") or "",
        "avatar_url": user.get("avatar_url", ""),
        "public_repos": user["public_repos"],
        "followers": user["followers"],
        "following": user["following"],
        "total_stars": total_stars,
        "profile_url": user["html_url"],
        "repositories": repos,
    }


async def _get_cached() -> dict:
    """Return cached GitHub data or fetch fresh."""
    key = f"github:{settings.github_username}"
    now = datetime.now(UTC)
    ttl = timedelta(seconds=settings.github_cache_ttl_seconds)

    if key in _mem_cache:
        data, expires = _mem_cache[key]
        if now < expires:
            return data

    try:
        data = await _fetch_github()
        _mem_cache[key] = (data, now + ttl)
        return data
    except Exception:
        # Return stale cache if available
        if key in _mem_cache:
            return _mem_cache[key][0]
        return STATIC_FALLBACK


@router.get("/github/stats", summary="Get GitHub profile statistics")
async def github_stats():
    return await _get_cached()


@router.get("/github/repositories", summary="Get GitHub repositories")
async def github_repos():
    data = await _get_cached()
    return data.get("repositories", [])
