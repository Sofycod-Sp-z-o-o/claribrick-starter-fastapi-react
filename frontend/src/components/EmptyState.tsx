import type { ReactNode } from "react";

/** What a page shows when there is nothing to show yet: one title, one line of explanation, and what to do next. */
export function EmptyState({
  title,
  children,
  action,
}: {
  title: string;
  children?: ReactNode;
  action?: ReactNode;
}) {
  return (
    <section className="empty-state">
      <h2 className="empty-state__title">{title}</h2>
      {children ? <p className="empty-state__text">{children}</p> : null}
      {action ? <div className="empty-state__action">{action}</div> : null}
    </section>
  );
}
