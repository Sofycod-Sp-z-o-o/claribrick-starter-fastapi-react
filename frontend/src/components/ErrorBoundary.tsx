import { Component, type ErrorInfo, type ReactNode } from "react";
import { EmptyState } from "./EmptyState";

interface Props {
  children: ReactNode;
}
interface State {
  failed: boolean;
}

/** A render error shows this page instead of a blank screen. Nothing about the error is shown or sent anywhere. */
export class ErrorBoundary extends Component<Props, State> {
  state: State = { failed: false };

  static getDerivedStateFromError(): State {
    return { failed: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    console.error("render error", error.name, info.componentStack?.split("\n")[1]?.trim());
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <main className="boundary">
        <EmptyState
          title="Something went wrong"
          action={
            <button
              type="button"
              className="button button--filled"
              onClick={() => window.location.reload()}
            >
              Reload the page
            </button>
          }
        >
          The page could not be shown. Reload it; if it happens again, tell the team.
        </EmptyState>
      </main>
    );
  }
}
