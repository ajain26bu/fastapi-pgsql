.PHONY: run test stop clean

run:
	docker compose down
	docker compose up --build --renew-anon-volumes

test:
	docker compose exec api uv run pytest tests/ -v

stop:
	docker compose down

clean:
	docker compose down -v
	docker system prune -f