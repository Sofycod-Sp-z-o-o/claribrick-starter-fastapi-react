import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "../App";
import { ThemeProvider } from "../theme/ThemeProvider";

export function renderApp(path = "/") {
  return render(
    <ThemeProvider>
      <MemoryRouter
        initialEntries={[path]}
        future={{ v7_startTransition: true, v7_relativeSplatPath: true }}
      >
        <App />
      </MemoryRouter>
    </ThemeProvider>,
  );
}

type Handler = (init: RequestInit | undefined) => { status: number; body?: unknown };

/** Replaces fetch with a table of answers by "METHOD path"; an unknown request fails the test. */
export function mockApi(routes: Record<string, Handler>) {
  const calls: string[] = [];
  const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const key = `${(init?.method ?? "GET").toUpperCase()} ${String(input)}`;
    calls.push(key);
    const handler = routes[key];
    if (!handler) throw new Error(`unexpected request ${key}`);
    const { status, body } = handler(init);
    return new Response(body === undefined ? null : JSON.stringify(body), {
      status,
      headers: { "Content-Type": status >= 400 ? "application/problem+json" : "application/json" },
    });
  });
  vi.stubGlobal("fetch", fetchMock);
  return { calls, fetchMock };
}

export const problem = (status: number, code: string, detail: string) => ({
  status,
  body: { type: `urn:problem:${code}`, title: code, status, code, detail },
});
export const ANONYMOUS = {
  "GET /api/auth/session": () => problem(401, "not_authenticated", "Sign in to continue."),
};
export const SIGNED_IN = {
  "GET /api/auth/session": () => ({
    status: 200,
    body: { user: { id: "1", email: "person@example.com", role: "admin" } },
  }),
};
