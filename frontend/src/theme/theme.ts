// The theme choice: "light", "dark" or "system" (the browser's own preference), kept in the browser.
export type ThemeChoice = "light" | "dark" | "system";
export const THEME_STORAGE_KEY = "starter-theme";
export const THEME_CHOICES: readonly ThemeChoice[] = ["light", "dark", "system"];

export function readStoredTheme(): ThemeChoice {
  try {
    const value = window.localStorage.getItem(THEME_STORAGE_KEY);
    return value === "light" || value === "dark" ? value : "system";
  } catch {
    return "system";
  }
}

export function storeTheme(choice: ThemeChoice): void {
  try {
    window.localStorage.setItem(THEME_STORAGE_KEY, choice);
  } catch {
    // storage may be blocked: the choice then lasts until the page is closed
  }
}
