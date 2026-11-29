// The API client: JSON over fetch, the session cookie travels with every request (same origin).
// Every error of the backend is application/problem+json {type, title, status, code, detail}.
export interface Problem {
  type: string;
  title: string;
  status: number;
  code: string;
  detail: string;
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;

  constructor(status: number, code: string, detail: string) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      credentials: "same-origin",
      ...init,
      headers: {
        Accept: "application/json",
        ...(init.body ? { "Content-Type": "application/json" } : {}),
        ...init.headers,
      },
    });
  } catch {
    throw new ApiError(
      0,
      "network_error",
      "The server cannot be reached. Check your connection and try again.",
    );
  }
  if (response.status === 204) return undefined as T;
  const text = await response.text();
  const body: unknown = text ? safeJson(text) : undefined;
  if (!response.ok) {
    const problem = body as Partial<Problem> | undefined;
    throw new ApiError(
      response.status,
      problem?.code ?? "unknown_error",
      problem?.detail ?? "Something went wrong. Try again.",
    );
  }
  return body as T;
}

function safeJson(text: string): unknown {
  try {
    return JSON.parse(text);
  } catch {
    return undefined;
  }
}

export interface User {
  id: string;
  email: string;
  role: "admin" | "user";
}

export const authApi = {
  session: () => api<{ user: User }>("/api/auth/session"),
  login: (email: string, password: string) =>
    api<{ user: User }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  logout: () => api<void>("/api/auth/logout", { method: "POST" }),
};

export const healthApi = {
  get: () =>
    api<{ status: string; version: string; database: string; migration: string }>("/api/health"),
};
