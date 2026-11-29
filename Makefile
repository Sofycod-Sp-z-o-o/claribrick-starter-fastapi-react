.PHONY: run test lint format seed migrate help

help: ## list the targets
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*##/ -/'

run: ## start the frontend, the backend and PostgreSQL (docker compose up)
	docker compose up --build

test: ## backend and frontend tests (starts PostgreSQL when needed)
	scripts/test.sh

lint: ## ruff, mypy, eslint, tsc
	scripts/lint.sh

format: ## ruff format and prettier
	scripts/format.sh

seed: ## create the first administrator in the running app (the password is printed once)
	docker compose exec backend python -m app.seed

migrate: ## apply the database migrations in the running app
	docker compose exec backend alembic upgrade head
