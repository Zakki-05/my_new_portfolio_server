"""Security utilities — input sanitisation and prompt injection defence."""
import html
import re

MAX_INPUT_LENGTH = 5000
PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"system\s*prompt",
    r"you\s+are\s+now",
    r"act\s+as\s+(a\s+)?(?!zakki)",
    r"forget\s+(everything|all|your)",
    r"jailbreak",
    r"dan\s+mode",
    r"<\|.*?\|>",
    r"\[INST\]",
    r"\[SYS\]",
]
_INJECTION_RE = re.compile(
    "|".join(PROMPT_INJECTION_PATTERNS),
    re.IGNORECASE,
)


def sanitize_text(text: str, max_length: int = MAX_INPUT_LENGTH) -> str:
    """Strip script/style blocks, HTML tags, and limit length."""
    cleaned = html.unescape(text)
    cleaned = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", cleaned, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", "", cleaned)   # strip remaining tags
    return cleaned[:max_length].strip()


def has_prompt_injection(text: str) -> bool:
    """Return True when the text looks like a prompt injection attempt."""
    return bool(_INJECTION_RE.search(text))


def safe_email(email: str) -> bool:
    pattern = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")
    return bool(pattern.match(email)) and len(email) <= 254
