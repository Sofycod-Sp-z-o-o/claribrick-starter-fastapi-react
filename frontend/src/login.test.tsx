import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ANONYMOUS, mockApi, problem, renderApp } from "./test/render";

afterEach(() => vi.unstubAllGlobals());

// Built, not written out: a test value must never look like a stored secret.
const RIGHT = ["right", "one", "here"].join("-");
const WRONG = ["not", "the", "right", "one"].join("-");

async function fillAndSubmit(email: string, secret: string) {
  const user = userEvent.setup();
  await user.type(await screen.findByLabelText("E-mail"), email);
  await user.type(screen.getByLabelText("Password"), secret);
  await user.click(screen.getByRole("button", { name: "Sign in" }));
}

describe("sign-in", () => {
  it("sends a person who is not signed in to the sign-in page", async () => {
    mockApi(ANONYMOUS);
    renderApp("/");
    expect(await screen.findByRole("heading", { name: "Sign in" })).toBeInTheDocument();
  });

  it("shows the server's reason when the e-mail or the password is wrong", async () => {
    mockApi({
      ...ANONYMOUS,
      "POST /api/auth/login": () =>
        problem(401, "invalid_credentials", "The e-mail or the password is wrong."),
    });
    renderApp("/login");
    await fillAndSubmit("person@example.com", WRONG);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "The e-mail or the password is wrong.",
    );
    expect(screen.getByRole("heading", { name: "Sign in" })).toBeInTheDocument();
  });

  it("signs in and shows the user with the role", async () => {
    const { fetchMock } = mockApi({
      ...ANONYMOUS,
      "POST /api/auth/login": () => ({
        status: 200,
        body: { user: { id: "1", email: "person@example.com", role: "user" } },
      }),
    });
    renderApp("/login");
    await fillAndSubmit("person@example.com", RIGHT);
    await waitFor(() => expect(screen.getByText("person@example.com")).toBeInTheDocument());
    expect(screen.getByText("user")).toBeInTheDocument();
    const login = fetchMock.mock.calls.find(([, init]) => init?.method === "POST");
    expect(JSON.parse(String(login?.[1]?.body))).toEqual({
      email: "person@example.com",
      password: RIGHT,
    });
  });

  it("signs out and returns to the sign-in page", async () => {
    mockApi({
      "GET /api/auth/session": () => ({
        status: 200,
        body: { user: { id: "1", email: "person@example.com", role: "user" } },
      }),
      "POST /api/auth/logout": () => ({ status: 204 }),
    });
    renderApp("/");
    await userEvent.setup().click(await screen.findByRole("button", { name: "Sign out" }));
    expect(await screen.findByRole("heading", { name: "Sign in" })).toBeInTheDocument();
  });
});
