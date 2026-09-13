.PHONY: up down status logs smoke verify

up:
	docker compose up --build

down:
	docker compose down

status:
	docker compose ps

logs:
	docker compose logs --tail=200 -f

smoke:
	python scripts/smoke.py

verify:
	docker compose config --quiet
