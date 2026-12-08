# Run the foundation locally

Install Python 3.12, uv, Node 24 with npm, and Docker Compose v2. Start each section in a new terminal at the repository root. The commands in these three blocks work in Bash and PowerShell. The current instance was validated on Linux.

## Database and API

```sh
python scripts/init_local.py
docker compose up -d --wait db
cd apps/api
uv sync --locked
uv run alembic upgrade head
uv run uvicorn app.main:app --host 127.0.0.1 --port 9000 --no-access-log
```

`/health/live` checks the process. `/health/ready` checks the schema revision in PostgreSQL. The migration user needs permission to enable the vector extension.

## Web

```sh
cd apps/web
npm ci
npm run build
npm run start
```

Open http://localhost:3000. Use the exact origin configured in the root .env. For frontend development use `npm run dev` in place of build/start. Use HTTPS for any non-loopback origin. The browser sends API requests through the Next.js same-origin rewrite. The default API target is port 9000 on loopback.

## Verify

Use a separate disposable PostgreSQL database ending in `_test` for API tests. Create it once with `docker compose exec db createdb -U nolentra nolentra_test`. Export DATABASE_URL pointing to that database, using your local credentials. On PowerShell use `$env:DATABASE_URL` in place of Bash's `export DATABASE_URL`. Avoid putting real credentials in shell history.

From apps/api, run `uv run alembic upgrade head`, `uv run pytest -q`, `uv run ruff check .`, `uv run ruff format --check .` and `uv run mypy app`. CI also exercises downgrade and re-upgrade on a new disposable database. Downgrading the foundation revision deletes application tables. For existing data use a verified backup and a reviewed forward migration.

From apps/web run `npm run lint`, `npm run build` and `npm run typecheck`. With both services running against disposable data, run `npx playwright install chromium` followed by `npm run test:e2e`. Set CHROMIUM_PATH only to select an existing compatible browser. Browser tests register synthetic accounts. Stop local servers with Ctrl+C and stop PostgreSQL with `docker compose stop db`; the named volume retains local data.
