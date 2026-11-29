"""Blog content endpoint (Markdown files served as JSON)."""
import re
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter()
BLOG_DIR = Path(__file__).parent.parent / "knowledge" / "blog"


def _parse_frontmatter(content: str) -> tuple[dict, str]:
    """Parse YAML-style frontmatter from Markdown."""
    if not content.startswith("---"):
        return {}, content
    end = content.find("---", 3)
    if end == -1:
        return {}, content
    front = content[3:end].strip()
    body = content[end + 3:].strip()
    meta: dict = {}
    for line in front.splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta, body


def _word_count(text: str) -> int:
    return len(re.findall(r"\w+", text))


@router.get("/blog", summary="Get blog post list")
async def get_blog():
    if not BLOG_DIR.exists():
        return []
    posts = []
    for md in sorted(BLOG_DIR.glob("*.md")):
        content = md.read_text(encoding="utf-8")
        meta, body = _parse_frontmatter(content)
        if meta.get("draft", "true").lower() == "true":
            continue
        slug = md.stem
        reading_time = max(1, _word_count(body) // 200)
        posts.append({
            "slug": slug,
            "title": meta.get("title", slug),
            "excerpt": meta.get("excerpt", body[:200] + "..."),
            "category": meta.get("category", "General"),
            "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
            "reading_time": reading_time,
            "published_at": meta.get("date"),
            "draft": False,
        })
    return posts


@router.get("/blog/{slug}", summary="Get blog post by slug")
async def get_blog_post(slug: str):
    if not BLOG_DIR.exists():
        raise HTTPException(status_code=404, detail="Blog post not found")
    md_path = BLOG_DIR / f"{slug}.md"
    if not md_path.exists():
        raise HTTPException(status_code=404, detail=f"Blog post '{slug}' not found")
    content = md_path.read_text(encoding="utf-8")
    meta, body = _parse_frontmatter(content)
    if meta.get("draft", "true").lower() == "true":
        raise HTTPException(status_code=404, detail="Blog post not published")
    return {
        "slug": slug,
        "title": meta.get("title", slug),
        "content": body,
        "category": meta.get("category", "General"),
        "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
        "reading_time": max(1, _word_count(body) // 200),
        "published_at": meta.get("date"),
    }
