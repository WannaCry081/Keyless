.PHONY: install generate-key run up down logs

install:
	uv sync

generate-key:
	uv run scripts/create_api_key.py

run:
	uv run -m app.main

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f
