import { useAuth } from "../auth/useAuth";
import { EmptyState } from "../components/EmptyState";

export function HomePage() {
  const { state } = useAuth();
  if (state.status !== "authenticated") return null;
  return (
    <>
      <h1 className="page-title">Welcome</h1>
      <p className="signed-in">
        Signed in as <strong>{state.user.email}</strong>{" "}
        <span className="chip">{state.user.role}</span>
      </p>
      <EmptyState title="Nothing here yet">
        This is the starting point of your product. Build your screens in src/pages.
      </EmptyState>
    </>
  );
}
