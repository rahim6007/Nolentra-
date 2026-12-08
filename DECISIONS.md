# Decisions

| Status | Decision | Reason and consequence |
| --- | --- | --- |
| Accepted by owner | GitHub repositories, hybrid inference, cloud deployment | Use a GitHub App and provider-neutral AI boundary. Production hosting and model selection remain open. |
| Accepted by owner, 2026-12-08 | Secure HttpOnly cookie sessions with CSRF protection | A browser can use server-revocable sessions without storing an access token in JavaScript. All writes require the configured Origin. Authenticated writes also require a session-bound CSRF header. |
| Implemented baseline | Next.js App Router, FastAPI, SQLAlchemy async, PostgreSQL 16/pgvector, Alembic | Follows blueprint §4. Local services use one browser origin. |
| Implemented baseline | An eight-hour session renewed by explicit rotation | Access requires a current database record. Logout removes it. Review absolute lifetime and renewal policy before a public pilot. |
| OPEN | Pilot audience, staging cloud and region, email service, GitHub App ownership and callback origin | Resolve before provisioning external services. |
| OPEN | Source retention/deletion and job queue | Before ingestion, choose fetch-on-demand vs retained content, and PostgreSQL jobs vs a managed queue. |
| OPEN | Pilot languages, inference providers, private-code routing policy and embedding model | Resolve using pilot repositories, privacy constraints and measured cost. |
