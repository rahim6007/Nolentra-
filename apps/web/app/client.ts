export type Identity = { id: string; email: string; csrf: string };
export type Workspace = { id: string; name: string; role: "owner" | "member" };
export type Repository = { id: string; full_name: string };

const messages: Record<string, string> = {
  registration_unavailable: "This email cannot be registered. Try signing in.",
  invalid_credentials: "Check your email and password.",
  invalid_input: "Check the fields and try again.",
  too_many_attempts: "Too many attempts. Try again in five minutes.",
  session_required: "Your session expired. Sign in again.",
  invalid_csrf: "Reload the page to refresh your session.",
  invalid_origin: "The server did not recognize this site’s origin.",
  workspace_unavailable: "You do not have access to this workspace.",
};
export class ApiError extends Error {
  constructor(
    readonly status: number,
    code: string,
  ) {
    super(
      messages[code] || "The request could not be completed. Please try again.",
    );
  }
}
export async function api<T>(
  path: string,
  options?: { body?: object; csrf?: string },
): Promise<T> {
  const response = await fetch("/api/v1/" + path, {
    method: options ? "POST" : "GET",
    credentials: "same-origin",
    cache: "no-store",
    headers: {
      ...(options?.body && { "Content-Type": "application/json" }),
      ...(options?.csrf && { "X-CSRF-Token": options.csrf }),
    },
    body: options?.body ? JSON.stringify(options.body) : undefined,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new ApiError(response.status, error.detail);
  }
  if (response.status === 204) return undefined as T;
  return response.json();
}
