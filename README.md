# CRM HCP Module (FastAPI + LangGraph + React + Redux)

This assignment scaffold includes:
- Backend: FastAPI with a LangGraph agent using Groq `gemma2-9b-it`
- Persistence: interaction logs stored in SQLite via SQLAlchemy
- Frontend: React + Redux for state management

## Backend
### Install
```bash
cd backend
pip install -r requirements.txt
```

### Configure environment variables
```bash
# from project root
copy .env.example .env
```

### Run
```bash
cd backend
uvicorn app:app --reload --port 8000
```

## Frontend
This scaffold provides a React + Redux UI. Since the project doesn’t enforce a specific bundler (Vite/CRA/Next), use your preferred React setup.

If you’re using Vite, typical flow:
```bash
cd frontend
npm install
npm run dev
```
(Your environment may require `npm run build` / `npm start` depending on tooling.)

---

## LangGraph Agent Architecture
The backend is structured around a **LangGraph supervisor** that routes a single user request into exactly one of five tools.

### 1) Supervisor routing node
- Node: `supervisor_route`
- Input: the raw user text (optionally containing HCP name, topics, and intent keywords)
- Output: a single intent label:
  - `log_interaction`
  - `edit_interaction`
  - `analyze_sentiment`
  - `schedule_followup`
  - `resource_recommender`

### 2) Tools (5 total)
1. **log_interaction**
   - Extracts HCP name, date (heuristic), and topics from text
   - Persists an interaction record to SQLite via SQLAlchemy

2. **edit_interaction**
   - Updates an existing record by **ID** or by **HCP name match**
   - Commits the updated prompt/topic back to SQLite

3. **analyze_sentiment**
   - Calls Groq model `gemma2-9b-it`
   - Returns one of: `Positive`, `Neutral`, `Negative`

4. **schedule_followup**
   - Produces a suggested follow-up date and task based on the discussion (heuristics + optional enrichment)

5. **resource_recommender**
   - Uses extracted topics to return relevant resource links (websites/PDF placeholders)

### 3) Data flow summary
User text → **Supervisor** (intent classification) → Selected **Tool** → Tool output (and optionally DB persistence) → API response.



