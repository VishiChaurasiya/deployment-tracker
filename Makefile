.PHONY: up down build test seed migrate logs clean

# Start all services
up:
	docker compose up --build -d

# Stop all services
down:
	docker compose down

# Rebuild containers
build:
	docker compose build --no-cache

# Run backend tests inside container
test:
	docker compose run --rm backend python -m pytest tests/ -v --tb=short

# Run database migrations
migrate:
	docker compose exec backend flask db upgrade

# Seed the database with demo data
seed:
	docker compose exec backend flask seed

# Initialize migrations (first time only)
migrate-init:
	docker compose exec backend flask db init
	docker compose exec backend flask db migrate -m "Initial migration"
	docker compose exec backend flask db upgrade

# View logs
logs:
	docker compose logs -f

# Clean everything (volumes included)
clean:
	docker compose down -v --remove-orphans
	docker system prune -f
