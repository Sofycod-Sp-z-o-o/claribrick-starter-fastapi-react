import { THEME_CHOICES, type ThemeChoice } from "../theme/theme";
import { useTheme } from "../theme/useTheme";

const LABEL: Record<ThemeChoice, string> = { light: "Light", dark: "Dark", system: "System" };

/** Light, dark or system; the choice is saved in the browser (the data-theme attribute of <html> follows it). */
export function ThemeSwitch() {
  const { choice, setChoice } = useTheme();
  return (
    <div className="theme-switch" role="group" aria-label="Theme">
      {THEME_CHOICES.map((c) => (
        <button
          key={c}
          type="button"
          className="theme-switch__option"
          aria-pressed={choice === c}
          onClick={() => setChoice(c)}
        >
          {LABEL[c]}
        </button>
      ))}
    </div>
  );
}
