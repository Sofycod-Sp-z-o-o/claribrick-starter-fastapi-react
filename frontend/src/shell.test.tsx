import { screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { render } from "@testing-library/react";
import { SIGNED_IN, mockApi, renderApp } from "./test/render";

afterEach(() => vi.unstubAllGlobals());

describe("the shell", () => {
  it("shows the top app bar, the navigation and the page after sign-in", async () => {
    mockApi(SIGNED_IN);
    renderApp("/");
    expect(await screen.findByText("Signed in as")).toBeInTheDocument();
    expect(screen.getByRole("banner")).toHaveTextContent("Claribrick starter");
    expect(screen.getByRole("navigation", { name: "Main" })).toHaveTextContent("Home");
    expect(screen.getByRole("heading", { name: "Nothing here yet" })).toBeInTheDocument();
  });

  it("shows the user and the role on the page after sign-in", async () => {
    mockApi(SIGNED_IN);
    renderApp("/");
    expect(await screen.findByText("person@example.com")).toBeInTheDocument();
    expect(screen.getByText("admin")).toBeInTheDocument();
  });

  it("shows the 404 page for an unknown address", async () => {
    mockApi(SIGNED_IN);
    renderApp("/no/such/page");
    expect(await screen.findByRole("heading", { name: "Page not found" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Go to the start page" })).toHaveAttribute("href", "/");
  });

  it("an error boundary shows a page instead of a blank screen", () => {
    const quiet = vi.spyOn(console, "error").mockImplementation(() => undefined);
    function Broken(): never {
      throw new Error("boom");
    }
    render(
      <ErrorBoundary>
        <Broken />
      </ErrorBoundary>,
    );
    expect(screen.getByRole("heading", { name: "Something went wrong" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reload the page" })).toBeInTheDocument();
    quiet.mockRestore();
  });
});
