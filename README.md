# ZAKKI.DEV — Backend API

FastAPI backend powering contact submissions, GitHub stats caching, AI chat streaming, Markdown blog posts, and lightweight analytics.

## API Endpoints (`/api/v1`)

- `GET /api/v1/health` — Service and database health check
- `GET /api/v1/profile` — Developer profile, skills, experience, education, and projects JSON
- `GET /api/v1/github/stats` — Cached GitHub profile & repository statistics with static fallback
- `POST /api/v1/contact` — Contact form submission with honeypot spam check, sanitization, and optional SMTP/DB persistence
- `POST /api/v1/chat` — SSE streaming AI assistant with prompt-injection defence and FAQ keyword fallback
- `GET /api/v1/blog/posts` & `GET /api/v1/blog/posts/{slug}` — Markdown blog articles
- `POST /api/v1/analytics/event` — Lightweight event tracking

## Running Locally

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Testing

```bash
pytest tests/ -v
```
