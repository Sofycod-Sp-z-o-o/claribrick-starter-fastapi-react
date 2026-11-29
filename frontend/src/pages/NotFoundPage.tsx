import { Link } from "react-router-dom";
import { EmptyState } from "../components/EmptyState";

export function NotFoundPage() {
  return (
    <EmptyState
      title="Page not found"
      action={
        <Link className="button button--filled" to="/">
          Go to the start page
        </Link>
      }
    >
      There is no page at this address.
    </EmptyState>
  );
}
