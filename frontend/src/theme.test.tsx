import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { THEME_STORAGE_KEY } from "./theme/theme";
import { ANONYMOUS, mockApi, renderApp } from "./test/render";

afterEach(() => vi.unstubAllGlobals());

describe("the theme switch", () => {
  it("sets data-theme and remembers the choice in the browser", async () => {
    mockApi(ANONYMOUS);
    renderApp("/login");
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "Dark" }));
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe("dark");
    await user.click(screen.getByRole("button", { name: "Light" }));
    expect(document.documentElement.getAttribute("data-theme")).toBe("light");
  });

  it("system removes data-theme so the browser's preference decides", async () => {
    mockApi(ANONYMOUS);
    renderApp("/login");
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "Dark" }));
    await user.click(screen.getByRole("button", { name: "System" }));
    expect(document.documentElement.hasAttribute("data-theme")).toBe(false);
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe("system");
  });

  it("starts from the saved choice", async () => {
    window.localStorage.setItem(THEME_STORAGE_KEY, "dark");
    mockApi(ANONYMOUS);
    renderApp("/login");
    expect(await screen.findByRole("button", { name: "Dark" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
  });
});
