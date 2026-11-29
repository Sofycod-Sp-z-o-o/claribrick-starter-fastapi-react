import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { readStoredTheme, storeTheme, type ThemeChoice } from "./theme";
import { ThemeContext } from "./themeContext";

/** Puts the choice on <html> as data-theme ("light" or "dark"); "system" removes it, so the browser's preference decides (styles/tokens.css). */
function applyChoice(choice: ThemeChoice): void {
  const root = document.documentElement;
  if (choice === "system") root.removeAttribute("data-theme");
  else root.setAttribute("data-theme", choice);
}

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [choice, setChoiceState] = useState<ThemeChoice>(() => readStoredTheme());

  useEffect(() => {
    applyChoice(choice);
  }, [choice]);

  const setChoice = useCallback((next: ThemeChoice) => {
    storeTheme(next);
    setChoiceState(next);
  }, []);

  const value = useMemo(() => ({ choice, setChoice }), [choice, setChoice]);
  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}
