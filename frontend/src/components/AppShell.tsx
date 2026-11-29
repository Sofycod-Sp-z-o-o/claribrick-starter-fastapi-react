import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/useAuth";
import { ErrorBoundary } from "./ErrorBoundary";
import { ThemeSwitch } from "./ThemeSwitch";

/** The frame of every page after sign-in: a top app bar, the navigation (a rail on wide screens, a bar on narrow ones) and the page. */
export function AppShell() {
  const { state, logout } = useAuth();
  const navigate = useNavigate();
  return (
    <div className="shell">
      <header className="top-app-bar">
        <span className="top-app-bar__title">Claribrick starter</span>
        <div className="top-app-bar__actions">
          <ThemeSwitch />
          {state.status === "authenticated" ? (
            <button
              type="button"
              className="button button--text"
              onClick={() => void logout().then(() => navigate("/login"))}
            >
              Sign out
            </button>
          ) : null}
        </div>
      </header>
      <nav className="navigation" aria-label="Main">
        <NavLink to="/" end className="navigation__item">
          <span className="navigation__icon" aria-hidden="true">
            ⌂
          </span>
          Home
        </NavLink>
      </nav>
      <main className="content">
        <ErrorBoundary>
          <Outlet />
        </ErrorBoundary>
      </main>
    </div>
  );
}
