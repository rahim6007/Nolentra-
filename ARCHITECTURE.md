# Foundation architecture

The browser calls Next.js on a single origin. Next.js forwards /api/v1 to FastAPI on a private address. The API authenticates a random opaque cookie against a SHA-256 digest in PostgreSQL. Argon2id protects passwords. CSRF tokens are derived from the session secret with a distinct label and returned only to same-origin clients. HTTP validation errors omit input values. The local connection uses secure cookies on localhost.

Workspaces and their owner memberships are inserted in one transaction. Workspace listings, repository collections, and individual repository metadata all query explicit membership. A missing resource and an inaccessible resource return the same error for each protected route. Alembic owns schema changes.

The standalone sample workbench contains three synthetic files. Its simulated answers, indexing, and installation picker are separate from authenticated application data. Future ingestion workers must pin revisions, bound resource usage, and treat every file as data. External model processing requires an explicit data policy. Models have no authorization role.
