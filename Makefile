# Development commands. Everything runs in Docker; you only need Docker and make.
# Keep each target a short command; put logic in scripts/.
#
# Local settings (not in git) can go in local.mk, e.g. APP_URL for `make smoke`, and
# compose.dev.override.yaml / compose.override.yaml can customize the containers.

DEV_URL ?= http://localhost:5173
APP_URL ?= http://localhost:8080
-include local.mk

# Dev containers run as your user, so files they create in the repository stay yours.
export HOST_UID := $(shell id -u)
export HOST_GID := $(shell id -g)

DEV := docker compose -f compose.dev.yaml $(if $(wildcard compose.dev.override.yaml),-f compose.dev.override.yaml)

.PHONY: dev stop logs test test-backend test-frontend e2e fmt api deploy smoke

dev: ## Start the dev environment with live reload
	$(DEV) up -d --build --renew-anon-volumes
	@echo "Dev: $(DEV_URL)"

stop: ## Stop the dev environment
	$(DEV) down

logs: ## Follow the production logs
	docker compose logs -f

test: test-backend test-frontend e2e ## Run all tests

test-backend: ## Backend tests (pytest)
	$(DEV) build api
	$(DEV) run --rm --no-deps api pytest

test-frontend: ## Frontend unit tests (Vitest)
	$(DEV) build web
	$(DEV) run --rm --no-deps web npm test

e2e: ## End-to-end tests (Playwright) against the production image
	./scripts/e2e.sh

fmt: ## Format the code (Ruff, Prettier)
	$(DEV) run --rm --no-deps api ruff format .
	$(DEV) run --rm --no-deps web npm run fmt

api: ## Regenerate the frontend API client from the backend OpenAPI schema
	$(DEV) run --rm --no-deps -T api python -m app.openapi > frontend/src/api/openapi.json
	$(DEV) run --rm --no-deps web npm run gen:api

deploy: ## Build and start production, then smoke test
	docker compose up -d --build
	./scripts/smoke.sh $(APP_URL)

smoke: ## Check that the running app answers
	./scripts/smoke.sh $(APP_URL)
