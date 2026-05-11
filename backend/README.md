## Backend
FastAPI app with LangGraph agent.

### Endpoints
- `GET /health`
- `POST /api/agent` with JSON body: `{ hcp_name, topic, prompt }`

### Env
Copy `.env.example` to `.env`.

### Notes
- Uses Groq model `gemma2-9b-it`.
- Stores interaction logs in SQLite (default from `DATABASE_URL`).

