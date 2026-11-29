"""Package init — expose all routers."""
from app.routers import analytics, blog, chat, contact, github, health, profile

__all__ = ["analytics", "blog", "chat", "contact", "github", "health", "profile"]
