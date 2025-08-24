# Learning Companion — Portia AI (AgentHack25)

A tiny end‑to‑end project that uses **Portia AI** to curate **micro‑lessons** for your downtime.
Give it a topic, skill level, and minutes you have; it returns a short video, a doc to skim,
and a practice challenge. The repo includes:

- `server/` — FastAPI backend that calls Portia (with a mock fallback if keys are missing).
- `web/` — Minimal, no-build frontend (HTML + Tailwind CDN) you can open directly in a browser.

> Works without keys (mock mode) so you can demo immediately. Add keys later to enable Portia.


## 1) Quickstart

### Dev prerequisites
- Python 3.10+
- (optional) uv or pip
- (optional) Any static server (or just open `web/index.html` directly)

### Setup & run
```bash
# 1. Backend
cd server
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # fill in keys when ready
uvicorn app.main:app --reload --port 8000

# 2. Frontend (open the file or serve it)
# Option A: Open web/index.html in your browser directly
# Option B: python -m http.server 5173 -d web  (then visit http://localhost:5173)
```

The frontend expects the backend at `http://localhost:8000` by default.
You can change this in `web/index.html` (look for `API_BASE`).

## 2) Environment variables

Create `server/.env` from `.env.example`:

```
# Required for Portia Cloud features and tool auth
PORTIA_API_KEY=

# At least one LLM key — first found wins (Portia fallback order)
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
MISTRAL_API_KEY=
GOOGLE_API_KEY=
AZURE_OPENAI_API_KEY=

# For the open-source "Search" tool (Tavily). Optional but recommended.
TAVILY_API_KEY=

# Toggle Portia on/off. If false or keys are missing, server uses mock responses.
USE_PORTIA=true
```

## 3) What the backend does

- Exposes **POST `/api/bundle`** with `{ topic, level, minutes }`.
- If `USE_PORTIA=true` and keys are present, it:
  - builds a Portia runner with default & open-source tools (e.g., Search/Extract),
  - plans & runs a task to curate: one short video, one doc, and a practice challenge,
  - returns a structured JSON `LearningBundle`.
- Otherwise returns a deterministic **mock** bundle for easy demos.

> The Portia integration uses their Python SDK and patterns from official docs.
> See code comments in `app/agents/lesson_agent.py` for the exact flow.

## 4) Endpoints

```
POST /api/bundle
Body: {
  "topic": "react performance",
  "level": "beginner" | "intermediate" | "advanced",
  "minutes": 10
}

GET /api/health
```

## 5) Repo tasks

- [ ] Replace mock UI with your own design or a Next.js front-end.
- [ ] Add user profiles & “downtime slots” (Google Calendar MCP or Portia Cloud tool).
- [ ] Persist history & feedback (Supabase MCP or simple SQLite via DBHub tool).
- [ ] Add audio summaries (ElevenLabs MCP) and spaced repetition cards.

## 6) Deploy

- **Backend**: Render, Railway, Fly.io, or Docker anywhere.
- **Frontend**: Any static host (GitHub Pages, Vercel static export, Netlify).

## 7) License

MIT — use it in the hackathon freely.