"""Identity, memberships, workspace-scoped repository metadata and rate limits."""

from alembic import op

revision = "0001_foundation"
down_revision = None


def upgrade():
    for statement in (
        "CREATE EXTENSION IF NOT EXISTS vector",
        "CREATE TABLE users (id uuid PRIMARY KEY, email varchar(254) NOT NULL UNIQUE, password_hash text NOT NULL)",
        "CREATE TABLE login_sessions (digest varchar(64) PRIMARY KEY, user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE, expires_at timestamptz NOT NULL)",
        "CREATE INDEX sessions_expiry ON login_sessions(expires_at)",
        "CREATE TABLE workspaces (id uuid PRIMARY KEY, name varchar(80) NOT NULL CHECK (length(trim(name)) > 0))",
        """CREATE TABLE workspace_members (
            workspace_id uuid REFERENCES workspaces ON DELETE CASCADE, user_id uuid REFERENCES users ON DELETE CASCADE,
            role varchar(12) NOT NULL CHECK (role IN ('owner','member')), PRIMARY KEY (workspace_id, user_id))""",
        "CREATE INDEX memberships_user ON workspace_members(user_id, workspace_id)",
        "CREATE TABLE repositories (id uuid PRIMARY KEY, workspace_id uuid NOT NULL REFERENCES workspaces ON DELETE CASCADE, full_name varchar(256) NOT NULL, UNIQUE(workspace_id, full_name))",
        "CREATE TABLE auth_limits (key text PRIMARY KEY, hits integer NOT NULL, until_at timestamptz NOT NULL)",
    ):
        op.execute(statement)


def downgrade():
    for table in (
        "auth_limits",
        "repositories",
        "workspace_members",
        "workspaces",
        "login_sessions",
        "users",
    ):
        op.drop_table(table)
