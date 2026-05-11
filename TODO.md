# crm-hcp-module TODO

- [x] Create project directory scaffold
- [x] Create backend FastAPI app with LangGraph agent using Groq gemma2-9b-it
- [x] Persist interaction logs to SQLite via SQLAlchemy
- [x] Create frontend React+Redux scaffolding (basic UI + async API call)
- [x] Add .env.example with GROQ_API_KEY and DATABASE_URL placeholders
- [x] Add .gitignore to ensure .env is not pushed
- [ ] Replace backend logic with LangGraph supervisor routing 5 tools:
  - [ ] log_interaction
  - [ ] edit_interaction
  - [ ] analyze_sentiment
  - [ ] schedule_followup
  - [ ] resource_recommender

