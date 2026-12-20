# Process Assist

A focused FastAPI and frontend reference dashboard inspired by the supplied refinery process-assist screens.

## Features

- JWT login and role authorization for admin, operator, and viewer users.
- MongoDB snapshots through Motor, with an automatic dummy-data fallback.
- KPI, summary, feed-rate, and filtered KPI API endpoints.
- Realtime-style dashboard refresh with an in-browser chat panel.
- A rule-based chatbot and optional LangChain/OpenAI integration.
- Login, JWT, dashboard, chat, and authorization tests.

## Quick Start

```powershell
cd E:\testing
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload
```

Serve the frontend with `python -m http.server 5500 --directory frontend`.
Open `http://127.0.0.1:5500`. Demo credentials are shown on the login screen.

## API Overview

- `POST /api/auth/login`: validates demo credentials and issues a signed JWT.
- `GET /api/auth/me`: returns the authenticated user and role.
- `GET /api/dashboard`: returns MongoDB KPI data or current dummy data.
- `POST /api/dashboard/snapshot`: saves data when operator/admin is authenticated.
- `GET /api/kpis?category=...`: retrieves filtered KPI rows.
- `POST /api/chat`: answers process questions from rules or OpenAI.
- `GET /api/health`: reports API and MongoDB availability.

## MongoDB

MongoDB is optional for the demo. The API starts with dummy KPI data when MongoDB is offline.
To use data persistence, set `MONGODB_URI` and `MONGODB_DB` in `.env`, start MongoDB, and post
to `/api/dashboard/snapshot` with an admin or operator bearer token.

## Optional OpenAI/LangChain

Set `OPENAI_API_KEY` in `.env` and install `langchain-openai` to replace the rule fallback:

```powershell
pip install langchain-openai
```

Without an API key, the chatbot remains fully functional using refinery-safe local keywords.

## Tests

```powershell
pytest -q
```
