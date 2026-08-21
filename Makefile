# Physics Playground - the single entry point for this repository.
#
# Everything this project needs is installed inside the Docker image.
# Nothing is ever installed on the host machine.
#
#   make build   build (or rebuild) the image
#   make up      start the server  (bind-mounts src/ for live editing)
#   make down    stop and remove the container
#
# Run `make help` for the full list.

COMPOSE_FILE := docker/compose.yaml
COMPOSE      := docker compose -f $(COMPOSE_FILE)
SERVICE      := web
PORT         ?= 8000

export PLAYGROUND_PORT := $(PORT)

.DEFAULT_GOAL := help
.PHONY: help build up down restart logs shell test lint urls clean

## help: show this message
help:
	@echo "Physics Playground"
	@echo
	@grep -E '^## ' $(MAKEFILE_LIST) | sed -e 's/## /  make /' -e 's/:/\t-/' | column -t -s '	'
	@echo
	@echo "  Override the host port with:  make up PORT=8080"

## build: build (or rebuild) the Docker image
build:
	$(COMPOSE) build

## up: start the server in the background and print its URL
up:
	$(COMPOSE) up --detach
	@echo
	@echo "  Physics Playground is running at  http://localhost:$(PORT)"
	@echo "  Follow the logs with              make logs"
	@echo "  Stop and clean up with            make down"

## down: stop the server and remove the container
down:
	$(COMPOSE) down --remove-orphans

## restart: recreate the container (needed only after changing compose/Dockerfile)
restart: down up

## logs: follow the server logs
logs:
	$(COMPOSE) logs --follow $(SERVICE)

## shell: open a shell inside the running container
shell:
	$(COMPOSE) exec $(SERVICE) /bin/bash

## test: run the physics and web test suite inside the container
test:
	$(COMPOSE) run --rm --no-deps $(SERVICE) \
		python -m pytest /app/tests -q -p no:cacheprovider

## urls: list every demo the server currently exposes
urls:
	@$(COMPOSE) run --rm --no-deps $(SERVICE) \
		python -c "from playground.registry import registry; \
[print(f'  http://localhost:$(PORT)/demos/{d.slug:<18} {d.status:<8} {d.title}') for d in registry().all()]"

## clean: remove the container and the built image
clean:
	$(COMPOSE) down --remove-orphans --rmi local --volumes
