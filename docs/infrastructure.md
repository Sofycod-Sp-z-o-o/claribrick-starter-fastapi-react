# Infrastructure

> **This file is a placeholder.** The Claribrick platform fills it with the infrastructure document of your project
> (Project pack → `docs/infrastructure.md`): where the product runs, the database, sign-in, file storage, domain, e-mail and budget.

## Until then: what this template does

- **Staging:** Google Cloud Run, deployed by `.github/workflows/deploy-staging.yml` through Workload Identity Federation (no stored key).
- **Database:** PostgreSQL (Cloud SQL), reached through a connection string kept in Secret Manager.
- **Migrations:** run as a Cloud Run job before the new revision gets traffic.
- **Local:** `docker compose up` (PostgreSQL, backend, frontend).
