"use client";
import { useEffect, useState, type FormEvent } from "react";
import {
  api,
  ApiError,
  type Identity,
  type Workspace,
  type Repository,
} from "./client";

function message(error: unknown) {
  return error instanceof ApiError
    ? error.message
    : "Could not reach Nolentra. Check your connection and try again.";
}
export default function Home() {
  const [user, setUser] = useState<Identity | null>(null);
  const [view, setView] = useState<
    | "loading"
    | "offline"
    | "login"
    | "register"
    | "spaces"
    | "create"
    | "workspace"
  >("loading");
  const [spaces, setSpaces] = useState<Workspace[]>([]);
  const [current, setCurrent] = useState<Workspace | null>(null);
  const [repos, setRepos] = useState<Repository[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const identity = await api<Identity>("auth/me");
        const list = await api<Workspace[]>("workspaces");
        if (active) {
          setUser(identity);
          setSpaces(list);
          setView("spaces");
        }
      } catch (e) {
        if (active) {
          if (e instanceof ApiError && e.status === 401) setView("login");
          else {
            setError(message(e));
            setView("offline");
          }
        }
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, []);
  async function perform(action: () => Promise<void>) {
    setError("");
    setBusy(true);
    try {
      await action();
    } catch (e) {
      if (user && e instanceof ApiError && e.status === 401) {
        setUser(null);
        setCurrent(null);
        setSpaces([]);
        setRepos([]);
        setView("login");
      }
      setError(message(e));
    } finally {
      setBusy(false);
    }
  }
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    await perform(async () => {
      if (view === "create" && user) {
        const workspace = await api<Workspace>("workspaces", {
          csrf: user.csrf,
          body: { name: data.get("name") },
        });
        setSpaces((previous) => [...previous, workspace]);
        setCurrent(workspace);
        setRepos([]);
        setView("workspace");
      } else {
        const identity = await api<Identity>("auth/" + view, {
          body: { email: data.get("email"), password: data.get("password") },
        });
        setUser(identity);
        setSpaces(await api<Workspace[]>("workspaces"));
        setView("spaces");
      }
    });
  }
  function choose(workspace: Workspace) {
    void perform(async () => {
      const list = await api<Repository[]>(
        "workspaces/" + workspace.id + "/repositories",
      );
      setCurrent(workspace);
      setRepos(list);
      setView("workspace");
    });
  }
  const sample = (
    <a className="sample" href="/sample.html">
      Explore a sample repository <span>→</span>
    </a>
  );
  return (
    <>
      <header>
        <div className="brand">
          <i aria-hidden="true" />
          Nolentra
        </div>
        {user && (
          <button
            disabled={busy}
            className="plain"
            onClick={() => {
              setError("");
              setView("spaces");
            }}
          >
            Workspaces
          </button>
        )}
        {user && (
          <button
            className="outline end"
            disabled={busy}
            onClick={() =>
              void perform(async () => {
                await api("auth/logout", { csrf: user.csrf });
                setUser(null);
                setSpaces([]);
                setRepos([]);
                setCurrent(null);
                setView("login");
              })
            }
          >
            Sign out
          </button>
        )}
      </header>
      <main>
        {error && <p role="alert">{error}</p>}
        {view === "loading" && <p role="status">Opening Nolentra…</p>}
        {view === "offline" && (
          <button onClick={() => location.reload()}>Retry connection</button>
        )}
        {(view === "login" || view === "register") && (
          <div className="auth">
            <section className="intro">
              <div className="mesh" aria-hidden="true">
                <b />
                <b />
                <b />
              </div>
              <small>Repository intelligence</small>
              <h1>Trace answers to source.</h1>
              <p>
                Explore a code question, follow its citations, and inspect the
                exact lines behind an answer.
              </p>
              {sample}
            </section>
            <section className="panel">
              <small>Workspace access</small>
              <h2>
                {view === "register" ? "Create an account" : "Welcome back"}
              </h2>
              <form onSubmit={submit}>
                <label>
                  Email address
                  <input
                    autoComplete="email"
                    type="email"
                    name="email"
                    required
                    maxLength={254}
                  />
                </label>
                <label>
                  Password
                  <input
                    key={view}
                    type="password"
                    autoComplete={
                      view === "register" ? "new-password" : "current-password"
                    }
                    name="password"
                    required
                    minLength={12}
                    maxLength={256}
                  />
                </label>
                {view === "register" && <p>Use at least 12 characters.</p>}
                <button disabled={busy}>
                  {busy
                    ? "Please wait…"
                    : view === "register"
                      ? "Create account"
                      : "Sign in"}
                </button>
              </form>
              <button
                className="text"
                disabled={busy}
                onClick={() => {
                  setError("");
                  setView(view === "login" ? "register" : "login");
                }}
              >
                {view === "login" ? "Create an account" : "Back to sign in"}
              </button>
            </section>
          </div>
        )}
        {view === "spaces" && (
          <>
            <small>{user?.email}</small>
            <div className="heading">
              <h1>Your workspaces</h1>
              <button
                disabled={busy}
                onClick={() => {
                  setError("");
                  setView("create");
                }}
              >
                Create workspace
              </button>
            </div>
            {spaces.length ? (
              <section className="panel">
                {spaces.map((w) => (
                  <button
                    className="item"
                    disabled={busy}
                    key={w.id}
                    onClick={() => choose(w)}
                  >
                    <b>{w.name}</b>
                    <span>{w.role} →</span>
                  </button>
                ))}
              </section>
            ) : (
              <section className="panel">
                <h2>Create your first workspace</h2>
                <p>
                  A workspace groups repositories and controls who can access
                  them.
                </p>
              </section>
            )}
            {sample}
          </>
        )}
        {view === "create" && (
          <section className="panel narrow">
            <small>Workspaces / New</small>
            <h1>Create workspace</h1>
            <form onSubmit={submit}>
              <label>
                Workspace name
                <input name="name" required maxLength={80} pattern=".*\S.*" />
              </label>
              <p>You’ll be the workspace owner.</p>
              <button disabled={busy}>Create workspace</button>
            </form>
            <button
              className="text"
              disabled={busy}
              onClick={() => setView("spaces")}
            >
              Cancel
            </button>
          </section>
        )}
        {view === "workspace" && current && (
          <>
            <small>Workspace / {current.role}</small>
            <h1>{current.name}</h1>
            <section className="panel">
              <h2>Repositories</h2>
              {repos.length ? (
                <ul>
                  {repos.map((r) => (
                    <li key={r.id}>{r.full_name}</li>
                  ))}
                </ul>
              ) : (
                <>
                  <p>
                    No repositories connected. GitHub App connection is planned
                    for the next milestone.
                  </p>
                  {sample}
                </>
              )}
            </section>
          </>
        )}
      </main>
    </>
  );
}
